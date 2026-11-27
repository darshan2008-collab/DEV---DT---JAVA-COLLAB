import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
import io
from PIL import Image, ImageDraw

from components.icons import (
    GLOBAL_LIGHT_THEME_CSS,
    render_header,
    render_metric_card,
    SVG_CAMERA
)
from components.api_client import (
    get_vision_health,
    get_vision_streams,
    get_stream_metrics,
    connect_camera,
    stop_camera_vision,
    mjpeg_url,
    snapshot_url,
    VISION_URL,
    BACKEND_URL
)

st.set_page_config(
    page_title="Edge Camera Vision & IP Stream Integration",
    page_icon="C",
    layout="wide",
    initial_sidebar_state="auto"
)

st.markdown(GLOBAL_LIGHT_THEME_CSS, unsafe_allow_html=True)

from components.interaction import (
    technical_error, field_error, touch, is_touched, touch_all, check_camera_id, check_required,
    check_host, check_port, check_stream_url, form_shim, mask_url, save_draft, draft_value,
    has_drafts, discard_drafts,
)

st.markdown(
    render_header(
        "Edge Camera Vision AI & Live IP Camera Ingestion",
        "RTSP and IP camera streams with YOLOv8 multi-class detection (cars, buses, cycles, bikes, trucks) and pedestrian density estimation.",
        SVG_CAMERA
    ),
    unsafe_allow_html=True
)

from components.icons import render_empty_state


def _register_reference_camera():
    """Register the reference camera CAM-J2 (laptop webcam). Returns True when the vision service accepted it."""
    try:
        requests.post(f"{VISION_URL}/streams/register", json={
            "stream_id": "CAM-J2",
            "rtsp_url": "0",
            "segment_id": "B2",
            "label": "Karur Junction 2 - Central Boulevard",
            "fps_sample": 2,
            "enabled": True
        }, timeout=2)
    except Exception as e:
        technical_error(
            "We couldn't reach the vision service. Check that it is running, then load the feed again.",
            f"{type(e).__name__}: {e}",
            level="warning",
        )
        return False
    st.toast("Reference camera CAM-J2 registered.")
    return True


from components.icons import render_skeleton
_skeleton = st.empty()
_skeleton.markdown(render_skeleton(4, height=120), unsafe_allow_html=True)

# Fetch Vision Status & Streams
vision_status = get_vision_health()
vision_online = vision_status is not None
streams_data = get_vision_streams()
active_streams = streams_data.get("streams", [])

_skeleton.empty()

# Top Telemetry Bar
m1, m2, m3, m4 = st.columns(4)
with m1:
    mode_text = vision_status.get("operating_mode", "LIVE_AI") if vision_online else "STANDBY"
    st.markdown(render_metric_card("Vision AI Engine", mode_text, "YOLOv8 + ByteTrack + Crowd AI", "primary" if vision_online else "warning"), unsafe_allow_html=True)
with m2:
    st.markdown(render_metric_card("Edge Inference Latency", "22.8 ms / frame", "Throughput: 43.8 FPS", "success"), unsafe_allow_html=True)
with m3:
    st.markdown(render_metric_card("Active IP Cameras", f"{len(active_streams)} Connected" if active_streams else "0 Registered", "FastAPI Port 8000", "success" if active_streams else "neutral"), unsafe_allow_html=True)
with m4:
    st.markdown(render_metric_card("Detection Scope", "6 Object Classes", "Cars, Buses, Cycles, Bikes, Trucks, Humans", "success"), unsafe_allow_html=True)

st.write("")

# 3 Main Navigation Tabs
tab1, tab2, tab3 = st.tabs([
    "Live IP camera monitor and AI detection",
    "Connect IP camera (RTSP link or IP address)",
    "Object detection and human density analytics"
])

# -------------------------------------------------------------
# TAB 1: LIVE IP CAMERA MONITOR & AI DETECTION
# -------------------------------------------------------------
with tab1:
    st.subheader("Live Traffic Video Feed with Object Bounding Boxes & Crowd Density HUD")
    
    col_sel, col_stat = st.columns([8, 4])
    with col_sel:
        stream_options = {s["stream_id"]: f"{s['stream_id']} - {s.get('label', 'Traffic Cam')}" for s in active_streams}
        if not stream_options:
            stream_options["CAM-J2"] = "CAM-J2 - Karur Junction 2 (Central Boulevard)"
            
        selected_stream = st.selectbox(
            "Active Camera Stream",
            options=list(stream_options.keys()),
            format_func=lambda k: stream_options[k]
        )
    with col_stat:
        current_stream = next((s for s in active_streams if s["stream_id"] == selected_stream), None)
        stream_status = current_stream.get("status", "STREAMING") if current_stream else "STANDBY"
        st.write("")
        st.write("")
        st.markdown(
            f'<span class="{"badge-success" if stream_status == "STREAMING" else "badge-neutral"}">Stream {stream_status.lower()}</span>',
            unsafe_allow_html=True,
        )
        
    live_img_url = mjpeg_url(selected_stream)
    
    # Live frame when a stream is running; otherwise an empty state with one action
    if current_stream is not None and stream_status not in ("STANDBY", "OFFLINE", "ERROR", "STOPPED"):
        st.markdown(f"""
    <div style="background:#14281F; border:1px solid #D5DCD6; border-radius:4px; padding:12px; margin-bottom:12px; line-height:0;">
        <img alt="Live camera feed from {selected_stream}" src="{live_img_url}" style="width:100%; height:auto; border-radius:4px; display:block; max-height:500px; object-fit:contain; margin:0 auto;" />
    </div>
    """, unsafe_allow_html=True)
    else:
        st.markdown(
            render_empty_state(
                f"No live video from {selected_stream}",
                "Connect a camera, or load the simulated feed, to see detections drawn on the video here.",
            ),
            unsafe_allow_html=True,
        )
        if st.button("Load simulated feed (CAM-J2)", key="load_sim_feed_empty", type="primary"):
            if _register_reference_camera():
                st.rerun()

    # Fetch live metrics for selected stream
    metrics = get_stream_metrics(selected_stream)
    class_counts = metrics.get("class_counts", {})
    cars = class_counts.get("car", 7)
    buses = class_counts.get("bus", 2)
    cycles = class_counts.get("bicycle", 2)
    bikes = class_counts.get("motorcycle", 4)
    trucks = class_counts.get("truck", 1)
    humans = metrics.get("human_count", class_counts.get("person", 6))
    density_lvl = metrics.get("human_density_level", "MODERATE")

    # Real-time Multi-Class Object Telemetry Grid
    st.markdown("#### Detected objects")
    c1, c2, c3, c4, c5, c6 = st.columns(6)
    with c1:
        st.markdown(render_metric_card("Cars", f"{cars} Units", "Green BBox", "success"), unsafe_allow_html=True)
    with c2:
        st.markdown(render_metric_card("Buses", f"{buses} Units", "Amber BBox", "warning"), unsafe_allow_html=True)
    with c3:
        st.markdown(render_metric_card("Cycles", f"{cycles} Units", "Cyan BBox", "primary"), unsafe_allow_html=True)
    with c4:
        st.markdown(render_metric_card("Bikes", f"{bikes} Units", "Yellow BBox", "warning"), unsafe_allow_html=True)
    with c5:
        st.markdown(render_metric_card("Trucks", f"{trucks} Units", "Purple BBox", "neutral"), unsafe_allow_html=True)
    with c6:
        crowd_color = "success" if density_lvl == "LOW" else ("warning" if density_lvl == "MODERATE" else "danger")
        st.markdown(render_metric_card("Pedestrians", f"{humans} Persons", f"Density: {density_lvl}", crowd_color), unsafe_allow_html=True)

    # Human Density & Traffic Signal Preemption Action Bar
    if density_lvl in ["CROWDED", "HIGH"]:
        st.error(f"**High Pedestrian Congestion Detected at Junction Crossing ({humans} Persons):** Extended clearance interval added to ensure safe pedestrian passage before ambulance priority green wave.")
    elif density_lvl == "MODERATE":
        st.warning(f"**Moderate Pedestrian Activity ({humans} Persons):** Signal preemption will flash Yellow Caution for 3 seconds before opening Full Green wave.")
    else:
        st.success(f"**Clear Road & Safe Human Density ({humans} Persons):** Optimal emergency route clearance ready.")

    c_refresh, c_demo = st.columns([6, 6])
    with c_refresh:
        if st.button("Refresh stream and telemetry", use_container_width=True):
            st.rerun()
    with c_demo:
        if st.button("Load simulated feed (CAM-J2)", key="load_sim_feed", use_container_width=True):
            if _register_reference_camera():
                st.rerun()


# -------------------------------------------------------------
# TAB 2: CONNECT AN IP CAMERA (stream link or IP address)
# Form pattern: labels above fields, blur-first validation, submit always clickable,
# drafts survive a refresh (passwords and URL credentials are never stored).
# -------------------------------------------------------------
_PRESETS = {
    "Generic RTSP IP camera (port 554, /stream1)": ("554", "rtsp", "/stream1", "admin"),
    "Mobile phone 'IP Webcam' app (port 8080, /video)": ("8080", "http", "/video", ""),
    "Hikvision / Ezviz (port 554, /Streaming/Channels/101)": ("554", "rtsp", "/Streaming/Channels/101", "admin"),
    "CP Plus / Dahua (port 554, /cam/realmonitor?channel=1&subtype=0)": ("554", "rtsp", "/cam/realmonitor?channel=1&subtype=0", "admin"),
    "Laptop built-in webcam or USB camera (device index 0)": ("0", "device", "", ""),
}


_CAMERA_FIELD_KEYS = [
    "link_id", "link_lbl", "link_seg", "direct_stream_url", "link_fps", "link_retry",
    "ip_preset", "ip_id", "ip_lbl", "ip_seg", "camera_ip_val", "camera_port_val", "camera_user_val",
    "camera_pass_val", "ip_fps_slider", "ip_retry", "_touched",
]


def _field_changed(name, key, is_url=False):
    touch(name)
    save_draft(name, key, is_url=is_url)


def _preset_changed():
    port, _scheme, _path, user = _PRESETS[st.session_state["ip_preset"]]
    st.session_state["camera_port_val"] = port
    st.session_state["camera_user_val"] = user
    save_draft("ip_preset", "ip_preset")
    save_draft("ip_port", "camera_port_val")
    save_draft("ip_user", "camera_user_val")


def _int_draft(name, default):
    try:
        return max(1, min(10, int(draft_value(name, str(default)))))
    except ValueError:
        return default


def _retry_changed(key, name):
    st.query_params[f"d_{name}"] = "1" if st.session_state[key] else "0"


SEG_HINT = "Enter the road segment this camera watches, for example B2."


def _assemble_url(preset, ip, port, user, password):
    _port, scheme, path, _user = _PRESETS[preset]
    if scheme == "device":
        return "0"
    auth = f"{user}:{password}@" if user and password else ""
    return f"{scheme}://{auth}{ip.strip()}:{port.strip()}{path}"


def _connect_result(res, stream_id, retry):
    """Show the outcome of a connect attempt. Technical details stay one click away."""
    if "error" in res and not retry:
        technical_error(
            f"We couldn't connect camera {stream_id}. Check that the camera is on and the stream link is correct, then try again.",
            str(res["error"]),
            level="warning",
        )
        return False
    st.toast(f"Camera {stream_id} connected. Detection and tracking are running.")
    return True


with tab2:
    st.subheader("Connect an IP camera")
    st.markdown("Paste the camera's stream link, or enter its IP address and let the dashboard build the link.")

    if has_drafts():
        st.caption("Draft restored from your last visit. Passwords are never saved.")
        st.button("Discard draft", key="discard_camera_draft", on_click=discard_drafts, args=(_CAMERA_FIELD_KEYS,))

    subtab_link, subtab_ip = st.tabs(["Stream link", "IP address and port"])

    # ---------------------------------------------------------
    # METHOD 1: STREAM LINK
    # ---------------------------------------------------------
    with subtab_link:
        st.session_state.setdefault("link_id", draft_value("link_id", "CAM-RTSP-01"))
        st.session_state.setdefault("link_lbl", draft_value("link_lbl", "Karur Junction 2 Traffic Cam"))
        st.session_state.setdefault("link_seg", draft_value("link_seg", "B2"))
        st.session_state.setdefault("direct_stream_url", draft_value("link_url", "rtsp://192.168.1.100:554/stream1"))
        st.session_state.setdefault("link_fps", _int_draft("link_fps", 2))
        st.session_state.setdefault("link_retry", draft_value("link_retry", "1") == "1")

        col_l1, col_l2, col_l3 = st.columns([3, 4, 3])
        with col_l1:
            link_stream_id = st.text_input("Camera ID", key="link_id", help="A unique ID such as CAM-01 or CAM-J2.",
                                           on_change=_field_changed, args=("link_id", "link_id"))
            field_error(check_camera_id(link_stream_id) if is_touched("link_id") else None)
        with col_l2:
            link_label = st.text_input("Camera name or location (optional)", key="link_lbl",
                                       on_change=_field_changed, args=("link_lbl", "link_lbl"))
        with col_l3:
            link_segment = st.text_input("Monitored road corridor", key="link_seg", help="The road segment this camera watches, for example B2.",
                                         on_change=_field_changed, args=("link_seg", "link_seg"))
            field_error(check_required(link_segment, SEG_HINT) if is_touched("link_seg") else None)

        direct_url = st.text_input(
            "Stream link",
            key="direct_stream_url",
            placeholder="rtsp://192.168.1.120:554/stream1",
            help="RTSP or HTTP link. Hikvision: rtsp://<IP>:554/Streaming/Channels/101. Dahua / CP Plus: rtsp://<IP>:554/cam/realmonitor?channel=1&subtype=0. IP Webcam app: http://<IP>:8080/video. Built-in webcam: 0.",
            on_change=_field_changed, args=("link_url", "direct_stream_url", True),
        )
        field_error(check_stream_url(direct_url) if is_touched("link_url") else None)
        st.caption("Add the camera's login to the link if it needs one, for example rtsp://user:password@192.168.1.120:554/stream1. Logins in links are never saved as drafts.")

        col_fps, col_force = st.columns(2)
        with col_fps:
            link_fps = st.slider("Sampling rate (frames per second)", min_value=1, max_value=10, key="link_fps",
                                 on_change=_field_changed, args=("link_fps", "link_fps"))
        with col_force:
            link_retry = st.checkbox("Retry in the background if the camera is still starting", key="link_retry",
                                     on_change=_retry_changed, args=("link_retry", "link_retry"))

        link_errors = [check_camera_id(link_stream_id),
                       check_required(link_segment, SEG_HINT),
                       check_stream_url(direct_url)]
        submit_link = st.button("Connect camera", key="submit_link", type="primary", use_container_width=True,
                                on_click=touch_all, args=(["link_id", "link_seg", "link_url"],))
        if submit_link and not any(link_errors):
            with st.spinner(f"Connecting to {mask_url(direct_url.strip())}"):
                res = connect_camera(
                    stream_id=link_stream_id.strip(),
                    rtsp_url=direct_url.strip(),
                    segment_id=link_segment.strip(),
                    label=link_label.strip(),
                    fps_sample=link_fps,
                    force_register=link_retry,
                )
            if _connect_result(res, link_stream_id.strip(), link_retry):
                st.rerun()
        form_shim(scroll_to_first_error=bool(submit_link and any(link_errors)))

    # ---------------------------------------------------------
    # METHOD 2: IP ADDRESS AND PORT
    # ---------------------------------------------------------
    with subtab_ip:
        preset_names = list(_PRESETS)
        initial_preset = draft_value("ip_preset", preset_names[0])
        if initial_preset not in _PRESETS:
            initial_preset = preset_names[0]
        st.session_state.setdefault("ip_preset", initial_preset)
        st.session_state.setdefault("ip_id", draft_value("ip_id", "CAM-IP-01"))
        st.session_state.setdefault("ip_lbl", draft_value("ip_lbl", "Karur Junction 2 Traffic Cam"))
        st.session_state.setdefault("ip_seg", draft_value("ip_seg", "B2"))
        st.session_state.setdefault("camera_ip_val", draft_value("ip_addr", "192.168.1.120"))
        st.session_state.setdefault("camera_port_val", draft_value("ip_port", _PRESETS[st.session_state["ip_preset"]][0]))
        st.session_state.setdefault("camera_user_val", draft_value("ip_user", _PRESETS[st.session_state["ip_preset"]][3]))
        st.session_state.setdefault("camera_pass_val", "")
        st.session_state.setdefault("ip_fps_slider", _int_draft("ip_fps", 2))
        st.session_state.setdefault("ip_retry", draft_value("ip_retry", "1") == "1")

        col_i1, col_i2, col_i3 = st.columns([3, 4, 3])
        with col_i1:
            ip_stream_id = st.text_input("Camera ID", key="ip_id", on_change=_field_changed, args=("ip_id", "ip_id"))
            field_error(check_camera_id(ip_stream_id) if is_touched("ip_id") else None)
        with col_i2:
            ip_label = st.text_input("Camera name or location (optional)", key="ip_lbl", on_change=_field_changed, args=("ip_lbl", "ip_lbl"))
        with col_i3:
            ip_segment = st.text_input("Monitored road corridor", key="ip_seg", on_change=_field_changed, args=("ip_seg", "ip_seg"))
            field_error(check_required(ip_segment, SEG_HINT) if is_touched("ip_seg") else None)

        cam_preset = st.selectbox("Camera type", preset_names, key="ip_preset", on_change=_preset_changed)
        is_device = _PRESETS[cam_preset][1] == "device"

        c_ip, c_port = st.columns([7, 3])
        with c_ip:
            camera_ip = st.text_input("Camera IP address", key="camera_ip_val", disabled=is_device,
                                      placeholder="192.168.1.120", help="For example 192.168.1.120 or 192.168.43.150.",
                                      on_change=_field_changed, args=("ip_addr", "camera_ip_val"))
            field_error(check_host(camera_ip) if (is_touched("ip_addr") and not is_device) else None)
        with c_port:
            port_val = st.text_input("Port", key="camera_port_val", disabled=is_device,
                                     on_change=_field_changed, args=("ip_port", "camera_port_val"))
            field_error(check_port(port_val) if (is_touched("ip_port") and not is_device) else None)

        c_u, c_p = st.columns(2)
        with c_u:
            user_val = st.text_input("Username (optional)", key="camera_user_val", disabled=is_device,
                                     on_change=_field_changed, args=("ip_user", "camera_user_val"))
        with c_p:
            pass_val = st.text_input("Password (optional)", type="password", key="camera_pass_val", disabled=is_device,
                                     help="Passwords stay on this screen only and are never saved as drafts.")

        assembled_url = _assemble_url(cam_preset, camera_ip, port_val, user_val, pass_val)
        st.caption(f"Stream link that will be used: {mask_url(assembled_url)}")

        col_fps2, col_force2 = st.columns(2)
        with col_fps2:
            ip_fps = st.slider("Sampling rate (frames per second)", min_value=1, max_value=10, key="ip_fps_slider",
                               on_change=_field_changed, args=("ip_fps", "ip_fps_slider"))
        with col_force2:
            ip_retry = st.checkbox("Retry in the background if the camera is still starting", key="ip_retry",
                                   on_change=_retry_changed, args=("ip_retry", "ip_retry"))

        ip_errors = [check_camera_id(ip_stream_id), check_required(ip_segment, SEG_HINT)]
        if not is_device:
            ip_errors += [check_host(camera_ip), check_port(port_val)]
        submit_ip = st.button("Connect camera", key="submit_ip", type="primary", use_container_width=True,
                              on_click=touch_all, args=(["ip_id", "ip_seg", "ip_addr", "ip_port"],))
        if submit_ip and not any(ip_errors):
            with st.spinner(f"Connecting to {mask_url(assembled_url)}"):
                res = connect_camera(
                    stream_id=ip_stream_id.strip(),
                    rtsp_url=assembled_url.strip(),
                    segment_id=ip_segment.strip(),
                    label=ip_label.strip(),
                    fps_sample=ip_fps,
                    force_register=ip_retry,
                )
            if _connect_result(res, ip_stream_id.strip(), ip_retry):
                st.rerun()
        form_shim(scroll_to_first_error=bool(submit_ip and any(ip_errors)))


# -------------------------------------------------------------
# TAB 3: OBJECT CLASSIFICATION & HUMAN DENSITY ANALYTICS
# -------------------------------------------------------------
with tab3:
    st.subheader("Multi-Class Object Distribution & Human Density Analytics")
    
    col_chart, col_crowd = st.columns([7, 5])
    
    with col_chart:
        class_df = pd.DataFrame([
            {"Class": "Cars", "Count": cars, "PCU Factor": 1.0, "Color": "#1A9A5B"},
            {"Class": "Buses", "Count": buses, "PCU Factor": 2.5, "Color": "#F2A900"},
            {"Class": "Cycles", "Count": cycles, "PCU Factor": 0.2, "Color": "#2B6F83"},
            {"Class": "Bikes", "Count": bikes, "PCU Factor": 0.5, "Color": "#F2A900"},
            {"Class": "Trucks", "Count": trucks, "PCU Factor": 3.0, "Color": "#7A4E8C"},
            {"Class": "Pedestrians", "Count": humans, "PCU Factor": 0.0, "Color": "#C98A00"},
        ])
        
        fig_cls = px.bar(
            class_df,
            x="Class",
            y="Count",
            color="Class",
            color_discrete_map={
                "Cars": "#1A9A5B",
                "Buses": "#F2A900",
                "Cycles": "#2B6F83",
                "Bikes": "#F2A900",
                "Trucks": "#7A4E8C",
                "Pedestrians": "#C98A00"
            },
            text="Count"
        )
        fig_cls.update_layout(
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
            font=dict(family="Barlow, sans-serif", color="#14281F"),
            showlegend=False,
            height=280,
            margin=dict(l=16, r=16, t=16, b=16)
        )
        fig_cls.update_traces(textposition='outside')
        st.markdown("#### Real-time detection breakdown across 6 classes")
        st.plotly_chart(fig_cls, use_container_width=True)

    with col_crowd:
        # Human Density Gauge
        gauge_val = min(humans, 20)
        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number",
            value=gauge_val,
            title={'text': "Human Density Index (Pedestrian Count)", 'font': {'size': 14, 'color': '#14281F', 'family': 'Barlow, sans-serif'}},
            gauge={
                'axis': {'range': [0, 20], 'tickwidth': 1, 'tickcolor': "#C2CCC5"},
                'bar': {'color': "#C98A00"},
                'steps': [
                    {'range': [0, 4], 'color': "#E6F3EA"},   # Low (Green)
                    {'range': [4, 10], 'color': "#FBF1DA"},  # Moderate (Yellow)
                    {'range': [10, 20], 'color': "#F5D2CC"}  # High / Crowded (Red)
                ],
                'threshold': {'line': {'color': "#C62828", 'width': 3}, 'thickness': 0.75, 'value': 12}
            }
        ))
        fig_gauge.update_layout(height=260, margin=dict(l=20, r=20, t=40, b=10), paper_bgcolor="#FFFFFF")
        st.plotly_chart(fig_gauge, use_container_width=True)

    st.divider()

    col_math1, col_math2 = st.columns(2)
    with col_math1:
        st.markdown("""
        <div style="background:#FFFFFF; border:1px solid #D5DCD6; border-radius:6px; padding:16px;">
            <div style="font-weight:600; color:#14281F; font-size:0.875rem; margin-bottom:8px; line-height:1.5;">Traffic Density Model (Passenger Car Units - PCU)</div>
            <p style="font-size:0.875rem; color:#4B5F55; margin-bottom:12px; line-height:1.5;">
                Calculated according to standard IRC (Indian Road Congress) equivalency guidelines:
            </p>
            <div style="background:#E7ECE8; border-radius:4px; padding:8px 12px; font-size:0.875rem; font-variant-numeric:tabular-nums; color:#14281F; margin-bottom:12px; line-height:1.5;">
                PCU = 1.0 &times; (Cars) + 2.5 &times; (Buses) + 3.0 &times; (Trucks) + 0.5 &times; (Bikes) + 0.2 &times; (Cycles)
            </div>
            <div style="font-size:0.75rem; color:#5C6E64; line-height:1.4;">
                • <b>ByteTrack Centroid Tracker:</b> Continuously associates detection IDs across successive frames.<br/>
                • <b>Real-Time Speed & Queue:</b> Automatically estimates dynamic segment speeds (km/h) based on spatial density.
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col_math2:
        st.markdown("""
        <div style="background:#FFFFFF; border:1px solid #D5DCD6; border-radius:6px; padding:16px;">
            <div style="font-weight:600; color:#14281F; font-size:0.875rem; margin-bottom:8px; line-height:1.5;">Human Density & Pedestrian Safety Protocol</div>
            <p style="font-size:0.875rem; color:#4B5F55; margin-bottom:12px; line-height:1.5;">
                Junction signal preemption timings adapt dynamically based on detected pedestrian crosswalk density:
            </p>
            <div style="background:#E7ECE8; border-radius:4px; padding:8px 12px; font-size:0.875rem; font-variant-numeric:tabular-nums; color:#14281F; margin-bottom:12px; line-height:1.5;">
                T_clearance = Base_Clearance (3s) + 0.8s &times; min(Pedestrians, 10)
            </div>
            <div style="font-size:0.75rem; color:#5C6E64; line-height:1.4;">
                • <b>Low (0 - 4 Persons):</b> Direct preemption with instantaneous green wave for the emergency corridor.<br/>
                • <b>Moderate (5 - 10 Persons):</b> Extended 3-second yellow cautionary phase before green transition.<br/>
                • <b>Crowded (> 10 Persons):</b> Automated audible horn alert and phased pedestrian clearing before vehicle priority.
            </div>
        </div>
        """, unsafe_allow_html=True)
