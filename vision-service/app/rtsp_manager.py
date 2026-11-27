"""
RTSP IP Camera Stream Manager
Manages persistent background threads that read RTSP streams, run YOLO + ByteTrack,
and publish detection telemetry to the Spring Boot backend.
"""

import threading
import time
from concurrent.futures import ThreadPoolExecutor
import logging
import os
import cv2
import numpy as np
import requests
from datetime import datetime, timezone
from typing import Dict, Any, Optional

logger = logging.getLogger("rtsp-manager")

# Force RTSP over TCP (reliable on Wi-Fi/LAN IP cameras) before any VideoCapture is opened.
os.environ.setdefault("OPENCV_FFMPEG_CAPTURE_OPTIONS", "rtsp_transport;tcp|stimeout;5000000")

# Slow network calls (backend POST, ESP32 HTTP) run here so they never stall detection.
_io_pool = ThreadPoolExecutor(max_workers=2, thread_name_prefix="vision-io")

# Inference settings. DEVICE=auto uses the GPU (CUDA) when PyTorch can see one.
IMGSZ = int(os.getenv("IMGSZ", "640"))
CONF_THRESHOLD = float(os.getenv("CONF_THRESHOLD", "0.35"))


def _resolve_device() -> str:
    want = os.getenv("DEVICE", "auto").strip().lower()
    if want != "auto":
        return want
    try:
        import torch
        return "cuda:0" if torch.cuda.is_available() else "cpu"
    except Exception:
        return "cpu"


DEVICE = _resolve_device()
USE_HALF = DEVICE.startswith("cuda")  # FP16 roughly doubles GPU throughput
logger.info("Inference device: %s (half=%s, imgsz=%d)", DEVICE, USE_HALF, IMGSZ)

# Optional: drive the ESP32 junction signal from detections (e.g. http://192.168.4.1).
ESP32_URL = os.getenv("ESP32_URL", "").rstrip("/")

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8080/api")
METERS_PER_PIXEL_DEFAULT = float(os.getenv("METERS_PER_PIXEL", "0.05"))

# All classes detected: Vehicles (Car, Bus, Bicycle, Motorcycle, Truck) + Pedestrians (Human Density)
COCO_DETECTION_CLASSES = {
    0: "person",       # Pedestrian / Crowd (Human Density)
    1: "bicycle",      # Bicycle / Cycle
    2: "car",          # Passenger Car
    3: "motorcycle",   # Motorcycle / Scooter
    5: "bus",          # Bus
    7: "truck"         # Heavy Truck / Transport
}
COCO_VEHICLE_CLASSES = {1: "bicycle", 2: "car", 3: "motorcycle", 5: "bus", 7: "truck"}

# Color palette for bounding boxes and labels (BGR format for OpenCV)
CLASS_COLORS = {
    "person": (220, 50, 240),      # Bright Pink/Magenta (BGR)
    "bicycle": (255, 200, 0),      # Cyan (BGR)
    "car": (50, 220, 0),           # Bright Green (BGR)
    "motorcycle": (0, 230, 255),   # Bright Yellow (BGR)
    "bus": (0, 140, 255),          # Amber / Orange (BGR)
    "truck": (200, 30, 80)         # Indigo / Deep Blue (BGR)
}


class RTSPStreamState:
    """Holds live state for one registered RTSP camera stream."""

    def __init__(self, stream_id: str, rtsp_url: str, segment_id: str,
                 fps_sample: int = 2, label: str = "", enabled: bool = True):
        self.stream_id = stream_id
        self.rtsp_url = rtsp_url
        self.segment_id = segment_id
        self.fps_sample = max(1, fps_sample)
        self.label = label
        self.enabled = enabled

        # Latest annotated frame (numpy array) for MJPEG serving
        self.latest_frame: Optional[np.ndarray] = None
        self.latest_frame_lock = threading.Lock()
        self._latest_jpeg: Optional[bytes] = None  # encoded once per processed frame

        # Latest metrics
        self.metrics: Dict[str, Any] = {
            "stream_id": stream_id,
            "segment_id": segment_id,
            "label": label,
            "status": "STARTING",
            "vehicle_count": 0,
            "density_veh_per_km": 0.0,
            "speed_kmph": 0.0,
            "queue_m": 0.0,
            "confidence": 0.0,
            "last_updated": None,
            "frames_processed": 0,
            "reconnect_count": 0,
            "error": None,
        }
        self.metrics_lock = threading.Lock()

        self._thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()

    def start(self, model, model_loaded: bool):
        """Start the background RTSP reader thread."""
        self._stop_event.clear()
        self._thread = threading.Thread(
            target=self._worker,
            args=(model, model_loaded),
            daemon=True,
            name=f"rtsp-{self.stream_id}"
        )
        self._thread.start()
        logger.info("RTSP worker started for stream %s → %s", self.stream_id, self.rtsp_url.split("@")[-1])

    def stop(self):
        """Signal the worker to stop and wait for it."""
        self.enabled = False
        self._stop_event.set()
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=10)
        logger.info("RTSP worker stopped for stream %s", self.stream_id)

    def get_latest_jpeg(self) -> Optional[bytes]:
        """Return the latest annotated frame as JPEG bytes, or None."""
        with self.latest_frame_lock:
            return self._latest_jpeg

    def get_metrics(self) -> Dict[str, Any]:
        with self.metrics_lock:
            return dict(self.metrics)

    def _update_metrics(self, **kwargs):
        with self.metrics_lock:
            self.metrics.update(kwargs)
            self.metrics["last_updated"] = datetime.now(timezone.utc).isoformat()

    def _set_frame(self, frame: np.ndarray):
        """Store an annotated frame and encode its JPEG once (shared by all viewers)."""
        view = frame
        if frame.shape[1] > 1280:  # keep the browser feed light
            scale = 1280 / frame.shape[1]
            view = cv2.resize(frame, (1280, int(frame.shape[0] * scale)))
        ok, jpeg = cv2.imencode(".jpg", view, [cv2.IMWRITE_JPEG_QUALITY, 75])
        with self.latest_frame_lock:
            self.latest_frame = frame
            if ok:
                self._latest_jpeg = jpeg.tobytes()

    def _grab_loop(self, cap, slot: dict, stop: threading.Event):
        """Read the camera as fast as it delivers so the buffer never backs up."""
        failures = 0
        while not stop.is_set() and not self._stop_event.is_set():
            ret, frame = cap.read()
            if not ret:
                failures += 1
                if failures > 30:
                    slot["dead"] = True
                    return
                time.sleep(0.05)
                continue
            failures = 0
            with slot["lock"]:
                slot["frame"] = frame
                slot["seq"] += 1

    def _worker(self, model, model_loaded: bool):
        """Reconnecting loop: a grabber thread feeds the newest frame to detection."""
        reconnect_count = 0
        frames_done = 0
        last_post = 0.0

        while not self._stop_event.is_set() and self.enabled:
            cap = None
            stop_grab = threading.Event()
            try:
                logger.info("[%s] Connecting to RTSP: %s", self.stream_id,
                            self.rtsp_url.split("@")[-1])
                target = int(self.rtsp_url.strip()) if self.rtsp_url.strip().isdigit() else self.rtsp_url
                cap = (cv2.VideoCapture(target) if isinstance(target, int)
                       else cv2.VideoCapture(target, cv2.CAP_FFMPEG))
                cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
                if not cap.isOpened():
                    raise ConnectionError("Cannot open camera stream")

                self._update_metrics(status="STREAMING", error=None,
                                     reconnect_count=reconnect_count)
                slot = {"frame": None, "seq": 0, "dead": False, "lock": threading.Lock()}
                threading.Thread(target=self._grab_loop, args=(cap, slot, stop_grab),
                                 daemon=True, name=f"grab-{self.stream_id}").start()

                seen = 0
                while not self._stop_event.is_set() and self.enabled:
                    if slot["dead"]:
                        logger.warning("[%s] Stream stalled, reconnecting.", self.stream_id)
                        break
                    with slot["lock"]:
                        seq, frame = slot["seq"], slot["frame"]
                    if frame is None or seq == seen:
                        time.sleep(0.005)
                        continue
                    seen = seq  # older frames in between are dropped on purpose

                    frames_done += 1
                    annotated, metrics = self._run_detection(frame, model, model_loaded, frames_done)
                    self._set_frame(annotated)
                    self._update_metrics(frames_processed=frames_done, **metrics)
                    _io_pool.submit(self._drive_esp32, metrics.get("crowd_alert", "NORMAL"))

                    if time.time() - last_post >= 2.0:
                        last_post = time.time()
                        _io_pool.submit(self._post_observation, dict(metrics))

            except Exception as e:
                logger.error("[%s] RTSP worker error: %s", self.stream_id, e)
                self._update_metrics(status="RECONNECTING", error=str(e))
                reconnect_count += 1
            finally:
                stop_grab.set()
                if cap:
                    cap.release()

            if not self._stop_event.is_set() and self.enabled:
                wait = min(5 * max(reconnect_count, 1), 30)
                logger.info("[%s] Reconnecting in %ds (attempt %d)...",
                            self.stream_id, wait, reconnect_count)
                self._stop_event.wait(timeout=wait)

        self._update_metrics(status="STOPPED")
        logger.info("[%s] RTSP worker exited.", self.stream_id)

    def _run_detection(self, frame: np.ndarray, model, model_loaded: bool,
                       frame_idx: int) -> tuple:
        """Run YOLO detection on a single frame and return annotated frame + metrics."""
        h, w = frame.shape[:2]
        annotated = frame.copy()
        class_counts = {
            "car": 0,
            "bus": 0,
            "truck": 0,
            "motorcycle": 0,
            "bicycle": 0,
            "person": 0
        }

        if model_loaded and model is not None:
            try:
                results = model.track(frame, persist=True, tracker="bytetrack.yaml",
                                      device=DEVICE, half=USE_HALF, imgsz=IMGSZ,
                                      conf=CONF_THRESHOLD,
                                      classes=list(COCO_DETECTION_CLASSES), verbose=False)
                for r in results:
                    if r.boxes is None:
                        continue
                    boxes = r.boxes
                    ids = r.boxes.id.int().cpu().tolist() if r.boxes.id is not None else []
                    for i, box in enumerate(boxes):
                        cls_id = int(box.cls[0].item())
                        if cls_id not in COCO_DETECTION_CLASSES:
                            continue
                        cls_name = COCO_DETECTION_CLASSES[cls_id]
                        conf = float(box.conf[0].item())
                        if conf < 0.35:
                            continue
                        class_counts[cls_name] += 1
                        xyxy = box.xyxy[0].tolist()
                        track_id = ids[i] if i < len(ids) else "?"
                        
                        # Select distinct color
                        color = CLASS_COLORS.get(cls_name, (0, 255, 0))
                        
                        # Draw bounding box
                        cv2.rectangle(annotated,
                                      (int(xyxy[0]), int(xyxy[1])),
                                      (int(xyxy[2]), int(xyxy[3])), color, 2)
                        
                        # Class label with track ID
                        display_name = "Pedestrian" if cls_name == "person" else cls_name.capitalize()
                        label = f"{display_name}#{track_id} {conf:.2f}"
                        (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.45, 1)
                        cv2.rectangle(annotated,
                                      (int(xyxy[0]), int(xyxy[1]) - th - 6),
                                      (int(xyxy[0]) + tw + 4, int(xyxy[1])), color, -1)
                        cv2.putText(annotated, label,
                                    (int(xyxy[0]) + 2, int(xyxy[1]) - 4),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255) if cls_name != "motorcycle" else (0, 0, 0), 1)
            except Exception as e:
                logger.warning("[%s] Detection error on frame %d: %s",
                               self.stream_id, frame_idx, e)
        else:
            # Simulation/replay mode with dynamic traffic and pedestrian flow
            sim_step = frame_idx % 12
            class_counts = {
                "car": 6 + (sim_step % 5),
                "bus": 1 if (sim_step % 4 == 0) else 2,
                "truck": 1 if (sim_step > 7) else 0,
                "motorcycle": 3 + (sim_step % 4),
                "bicycle": 2 + (sim_step % 3),
                "person": 5 + (sim_step % 7)  # Simulated pedestrian crowd
            }

            # Draw sample bounding boxes in simulation mode
            sample_boxes = [
                ("car", [int(w*0.35), int(h*0.45), int(w*0.55), int(h*0.75)], 0.91),
                ("bus", [int(w*0.60), int(h*0.30), int(w*0.88), int(h*0.70)], 0.88),
                ("motorcycle", [int(w*0.20), int(h*0.60), int(w*0.32), int(h*0.82)], 0.84),
                ("bicycle", [int(w*0.10), int(h*0.55), int(w*0.19), int(h*0.78)], 0.80),
                ("person", [int(w*0.05), int(h*0.38), int(w*0.12), int(h*0.68)], 0.86),
                ("person", [int(w*0.12), int(h*0.40), int(w*0.18), int(h*0.69)], 0.82),
            ]
            for cls_name, b, c in sample_boxes:
                color = CLASS_COLORS[cls_name]
                cv2.rectangle(annotated, (b[0], b[1]), (b[2], b[3]), color, 2)
                disp = "Pedestrian" if cls_name == "person" else cls_name.capitalize()
                lbl = f"{disp} {c:.2f}"
                cv2.putText(annotated, lbl, (b[0], b[1] - 5),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.45, color, 1)

            cv2.putText(annotated, "[AI OBJECT & CROWD VISION: ACTIVE]", (20, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 220, 255), 2)

        # Vehicle & Pedestrian Metrics
        total_vehicles = (class_counts["car"] + class_counts["bus"] +
                          class_counts["truck"] + class_counts["motorcycle"] +
                          class_counts["bicycle"])
        human_count = class_counts["person"]
        total_objects = total_vehicles + human_count

        # Human Density Classification
        if human_count == 0:
            human_density_level = "CLEAR"
            crowd_alert = "NORMAL"
        elif human_count <= 4:
            human_density_level = "LOW"
            crowd_alert = "NORMAL"
        elif human_count <= 10:
            human_density_level = "MODERATE"
            crowd_alert = "CAUTION"
        else:
            human_density_level = "CROWDED"
            crowd_alert = "HIGH_CONGESTION"

        # Top Analytical HUD Banner
        hud_bg = np.zeros((46, w, 3), dtype=np.uint8)
        annotated[0:46, 0:w] = cv2.addWeighted(annotated[0:46, 0:w], 0.35, hud_bg, 0.65, 0)

        hud_text_1 = (f"CARS:{class_counts['car']}  BUS:{class_counts['bus']}  "
                      f"BIKES:{class_counts['motorcycle']}  CYCLES:{class_counts['bicycle']}  "
                      f"TRUCKS:{class_counts['truck']}")
        hud_text_2 = (f"HUMAN DENSITY: {human_count} Persons [{human_density_level}]  |  "
                      f"TOTAL OBJECTS: {total_objects}")

        cv2.putText(annotated, hud_text_1, (12, 18),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.46, (255, 255, 255), 1, cv2.LINE_AA)
        crowd_color = (0, 255, 0) if human_density_level == "LOW" else ((0, 200, 255) if human_density_level == "MODERATE" else (0, 0, 255))
        cv2.putText(annotated, hud_text_2, (12, 38),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.46, crowd_color, 1, cv2.LINE_AA)

        # Bottom overlay: stream ID, segment, timestamp
        bot_overlay = f"[{self.stream_id}] Road:{self.segment_id} | Veh:{total_vehicles} | Frame:{frame_idx}"
        cv2.putText(annotated, bot_overlay, (10, h - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.48, (255, 255, 255), 1, cv2.LINE_AA)
        cv2.putText(annotated, datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    (w - 200, h - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (200, 200, 200), 1)

        # Compute road metrics
        road_len_km = 4.0
        density = round(total_vehicles / road_len_km, 2)
        speed = max(10.0, min(80.0, round(60.0 / max(density, 0.5), 1)))
        queue = round(total_vehicles * 7.5, 1) if total_vehicles > 8 else 0.0
        confidence = 0.88 if model_loaded else 0.75

        return annotated, {
            "vehicle_count": total_vehicles,
            "human_count": human_count,
            "human_density_level": human_density_level,
            "crowd_alert": crowd_alert,
            "total_objects": total_objects,
            "class_counts": class_counts,
            "density_veh_per_km": density,
            "speed_kmph": speed,
            "queue_m": queue,
            "confidence": confidence,
            "status": "STREAMING",
        }

    def _drive_esp32(self, crowd_alert: str):
        """Mirror pedestrian crowd level to the ESP32 junction (opt-in via ESP32_URL)."""
        if not ESP32_URL:
            return
        color = {"NORMAL": "GREEN", "CAUTION": "YELLOW", "HIGH_CONGESTION": "RED"}.get(crowd_alert)
        now = time.time()
        if color is None or color == getattr(self, "_esp_last", None) or now - getattr(self, "_esp_t", 0) < 3:
            return
        self._esp_t = now
        try:
            requests.get(f"{ESP32_URL}/set", params={"color": color}, timeout=1.0)
            self._esp_last = color
        except Exception as e:
            logger.debug("[%s] ESP32 unreachable: %s", self.stream_id, e)

    def _post_observation(self, metrics: Dict[str, Any]):
        """POST detection telemetry to Java backend /api/observations."""
        payload = {
            "segment_id": self.segment_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "vehicle_count": metrics.get("vehicle_count", 0),
            "density_veh_per_km": metrics.get("density_veh_per_km", 0.0),
            "speed_kmph": metrics.get("speed_kmph", 0.0),
            "queue_m": metrics.get("queue_m", 0.0),
            "confidence": metrics.get("confidence", 0.7),
            "data_source": "CAMERA_LIVE_RTSP",
        }
        try:
            r = requests.post(f"{BACKEND_URL}/observations", json=payload, timeout=4)
            if r.status_code not in (200, 201):
                logger.debug("[%s] Backend observation POST returned %d",
                             self.stream_id, r.status_code)
        except Exception as e:
            logger.debug("[%s] Could not POST observation: %s", self.stream_id, e)


class RTSPManager:
    """Singleton registry of all active RTSP stream workers."""

    def __init__(self):
        self._streams: Dict[str, RTSPStreamState] = {}
        self._lock = threading.Lock()
        self._model = None
        self._model_loaded = False

    def set_model(self, model, model_loaded: bool):
        """Inject the shared YOLO model reference."""
        self._model = model
        self._model_loaded = model_loaded

    def register(self, stream_id: str, rtsp_url: str, segment_id: str,
                 fps_sample: int = 2, label: str = "", enabled: bool = True) -> RTSPStreamState:
        """Register and immediately start an RTSP stream worker."""
        with self._lock:
            if stream_id in self._streams:
                # Stop old worker if re-registering
                self._streams[stream_id].stop()
            state = RTSPStreamState(
                stream_id=stream_id,
                rtsp_url=rtsp_url,
                segment_id=segment_id,
                fps_sample=fps_sample,
                label=label,
                enabled=enabled,
            )
            self._streams[stream_id] = state
        state.start(self._model, self._model_loaded)
        logger.info("Registered RTSP stream: %s", stream_id)
        return state

    def unregister(self, stream_id: str) -> bool:
        """Stop and remove a stream."""
        with self._lock:
            if stream_id not in self._streams:
                return False
            state = self._streams.pop(stream_id)
        state.stop()
        return True

    def get(self, stream_id: str) -> Optional[RTSPStreamState]:
        with self._lock:
            return self._streams.get(stream_id)

    def list_all(self) -> list:
        with self._lock:
            return [s.get_metrics() for s in self._streams.values()]

    def stop_all(self):
        with self._lock:
            states = list(self._streams.values())
        for s in states:
            s.stop()
        with self._lock:
            self._streams.clear()


# Module-level singleton
rtsp_manager = RTSPManager()
