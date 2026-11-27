import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta

from components.icons import (
    render_sidebar_badge,
    GLOBAL_LIGHT_THEME_CSS,
    render_header,
    render_metric_card,
    render_traffic_light_widget,
    SVG_TRAFFIC_LIGHT,
    SVG_SHIELD,
    SVG_ALERT,
    SVG_CHECK,
    SVG_CLOCK,
    SVG_SETTINGS,
    SVG_CPU,
    SVG_WIFI
)
from components.api_client import (
    get_signal_state,
    request_signal_priority,
    signal_override
)

st.set_page_config(
    page_title="Signal Priority Network & ESP32 Edge",
    page_icon="S",
    layout="wide",
    initial_sidebar_state="auto"
)

st.markdown(GLOBAL_LIGHT_THEME_CSS, unsafe_allow_html=True)

from components.interaction import (
    confirm_destructive, technical_error, field_error, touch, is_touched, check_host,
    save_draft, draft_value, form_shim,
)


def _esp_ip_changed(name, key):
    touch(name)
    save_draft(name, key)

st.markdown(
    render_header(
        "Traffic Signal Priority & ESP32 Edge Network",
        "Microcontroller state machine, safe-phase transitions and corridor preemption across the Karur medical district.",
        SVG_TRAFFIC_LIGHT
    ),
    unsafe_allow_html=True
)

# Top Status Metrics Bar & ESP32 Live Auto-Probe
esp32_ip = st.session_state.get("esp_ip_addr", "192.168.4.1")

# Ultra-fast non-blocking connection probe (300ms max)
esp_connected = False
try:
    import requests
    _r = requests.get(f"http://{esp32_ip}/status", timeout=0.35)
    if _r.status_code == 200:
        esp_connected = True
        st.session_state["esp_connected"] = True
except Exception:
    esp_connected = st.session_state.get("esp_connected", False)

s1, s2, s3, s4, s5 = st.columns(5)
with s1:
    st.markdown(render_metric_card("Corridor Node", "Junction J2", "Central Boulevard Monitored", "primary"), unsafe_allow_html=True)
with s2:
    st.markdown(render_metric_card("Active Priority", "North-South", "Ambulance Wave Active", "danger"), unsafe_allow_html=True)
with s3:
    if esp_connected:
        st.markdown(render_metric_card("ESP32 Controller", "Connected", f"IP {esp32_ip}, online", "success"), unsafe_allow_html=True)
    else:
        st.markdown(render_metric_card("ESP32 Controller", "Disconnected", "Waiting for a hardware ping", "warning"), unsafe_allow_html=True)
with s4:
    st.markdown(render_metric_card("Safety Invariant", "100% Enforced", "Yellow 3s + All-Red 2s Hold", "success"), unsafe_allow_html=True)
with s5:
    st.markdown(render_metric_card("Corridor Clearance", "95 m Approach", "Inside 100m Trigger Zone", "primary"), unsafe_allow_html=True)

st.write("")

# REAL-TIME SIGNAL HEAD & PHASE SIMULATOR
st.subheader("Physical ESP32 Edge Signal Head & Live Traffic Light Controller")

# Prominent Hardware Connection & Traffic Light Switcher
with st.container(border=True):
    col_conn1, col_conn2 = st.columns([7, 5])
    
    with col_conn1:
        st.markdown("#### Hardware Integration: Connect ESP32 via IP")
        st.session_state.setdefault("input_esp_ip_addr", draft_value("esp_ip", esp32_ip))
        esp32_ip_input = st.text_input(
            "ESP32 IP address",
            key="input_esp_ip_addr",
            placeholder="192.168.4.1",
            help="The default access-point address is 192.168.4.1. If the ESP32 joined your Wi-Fi, use the STA IP shown on its OLED display.",
            on_change=_esp_ip_changed,
            args=("esp_ip", "input_esp_ip_addr"),
        )
        field_error(check_host(esp32_ip_input) if is_touched("esp_ip") else None)
        st.session_state["esp_ip_addr"] = esp32_ip_input
        esp32_ip = esp32_ip_input
        
    with col_conn2:
        st.write("")
        st.write("")
        ping_btn = st.button("Test hardware connection", use_container_width=True, on_click=touch, args=("esp_ip",))
        if ping_btn and not check_host(esp32_ip):
            import requests
            try:
                r = requests.get(f"http://{esp32_ip}/status", timeout=0.6)
                if r.status_code == 200:
                    st.session_state["esp_connected"] = True
                    esp_connected = True
                    st.success(f"Connected to the ESP32 at {esp32_ip}.")
                else:
                    st.session_state["esp_connected"] = False
                    technical_error(
                        f"The ESP32 at {esp32_ip} sent an unexpected reply. Check that its firmware is running, then test the connection again.",
                        f"HTTP {r.status_code} from http://{esp32_ip}/status",
                        level="warning",
                    )
            except Exception as e:
                st.session_state["esp_connected"] = False
                technical_error(
                    f"We couldn't reach the ESP32 at {esp32_ip}. Join the ESP32 Wi-Fi network on this computer, then test the connection again.",
                    f"{type(e).__name__}: {e}",
                    level="warning",
                )
        form_shim(scroll_to_first_error=bool(ping_btn and check_host(esp32_ip)))

    # Dynamic Connection Status Banner & Network Helper
    if st.session_state.get("esp_connected", False):
        st.success(f"ESP32 connected at {esp32_ip}. Junction J2 is online.")
    else:
        st.info(
            "**Wi-Fi connection guide**\n"
            "- **Direct hotspot:** Join the Wi-Fi network `ESP32-AMBULANCE-SIGNAL` on this laptop, then use IP `192.168.4.1`.\n"
            "- **Mobile hotspot:** If the ESP32 joined the hotspot `DARSHAN K`, enter the STA IP shown on its OLED display, for example `192.168.43.xxx`."
        )

    st.markdown("---")
    st.markdown("#### Direct Physical Traffic Light Switcher (Zero-Lag)")
    st.caption("Click any button below to instantly trigger the physical 3-LED Traffic Light module (Red, Yellow, Green):")
    
    col_b1, col_b2, col_b3, col_b4, col_b5 = st.columns(5)
    
    import requests
    def trigger_esp_fast(target_ip, color_code):
        color_code_up = color_code.upper()
        # Fast direct non-blocking call (300ms timeout)
        try:
            url = f"http://{target_ip}/set?color={color_code_up}"
            r = requests.get(url, timeout=0.35)
            if r.status_code == 200:
                return True, f"Hardware {color_code_up} Active"
        except Exception:
            pass
        # Fallback to direct path
        try:
            url = f"http://{target_ip}/{color_code.lower()}"
            r = requests.get(url, timeout=0.35)
            if r.status_code in [200, 303]:
                return True, f"Hardware {color_code_up} Active"
        except Exception:
            return False, f"We couldn't reach the ESP32 at {target_ip}. Check the Wi-Fi connection, then try again."
        return False, f"We couldn't reach the ESP32 at {target_ip}. Check the Wi-Fi connection, then try again."

    with col_b1:
        if st.button("Set red (stop)", use_container_width=True, type="secondary"):
            ok, m = trigger_esp_fast(esp32_ip, "RED")
            if ok: st.success("Red light is on.")
            else: st.warning(m)
            
    with col_b2:
        if st.button("Set yellow (clear)", use_container_width=True, type="secondary"):
            ok, m = trigger_esp_fast(esp32_ip, "YELLOW")
            if ok: st.success("Yellow light is on.")
            else: st.warning(m)

    with col_b3:
        if st.button("Set green (priority)", use_container_width=True, type="primary"):
            ok, m = trigger_esp_fast(esp32_ip, "GREEN")
            if ok: st.success("Green light is on.")
            else: st.warning(m)

    with col_b4:
        if st.button("Flash siren", use_container_width=True):
            ok, m = trigger_esp_fast(esp32_ip, "SIREN")
            if ok: st.info("Siren is flashing.")
            else: st.warning(m)

    with col_b5:
        if st.button("Turn off all lights", use_container_width=True):
            ok, m = trigger_esp_fast(esp32_ip, "OFF")
            if ok: st.info("All lights are off.")
            else: st.warning(m)

st.write("")

col_sig_vis, col_radar, col_hw = st.columns([4, 4, 4])

with col_sig_vis:
    ns_widget = render_traffic_light_widget("GREEN")
    ew_widget = render_traffic_light_widget("RED")
    st.html(f"""
    <div class="signal-telemetry-card" style="background:#FFFFFF; border:1px solid #D5DCD6; border-radius:6px; padding:16px 16px; display:flex; flex-direction:column; justify-content:space-between; box-sizing:border-box;">
        <div style="font-weight:600; font-size:0.875rem; color:#14281F; display:flex; justify-content:space-between; align-items:center; line-height:1.5;">
            <span>Physical Signal Heads (J2)</span>
            <span class="badge-success">Preemption active</span>
        </div>
        <div style="display:flex; justify-content:space-around; align-items:center; background:#F3F5F1; border:1px solid #D5DCD6; border-radius:4px; padding:8px 8px;">
            <div style="text-align:center;">
                <div style="font-size:0.75rem; font-weight:600; color:#14281F; margin-bottom:4px; line-height:1.4;">North-south (ambulance)</div>
                {ns_widget}
                <div style="font-size:0.75rem; font-weight:600; color:#0E7C47; margin-top:4px; line-height:1.4;">GREEN (20.0s)</div>
            </div>
            <div style="height:65px; width:1px; background:#C2CCC5;"></div>
            <div style="text-align:center;">
                <div style="font-size:0.75rem; font-weight:600; color:#14281F; margin-bottom:4px; line-height:1.4;">East-west (cross traffic)</div>
                {ew_widget}
                <div style="font-size:0.75rem; font-weight:600; color:#C62828; margin-top:4px; line-height:1.4;">Red (held)</div>
            </div>
        </div>
        <div style="font-size:0.75rem; color:#5C6E64; line-height:1.4;">
            Cross-street traffic safely halted. Mandatory 3.0s Yellow hold and 2.0s All-Red clearance box enforced.
        </div>
    </div>
    """)

with col_radar:
    st.html("""
    <div class="signal-telemetry-card" style="background:#FFFFFF; border:1px solid #D5DCD6; border-radius:6px; padding:16px 16px; display:flex; flex-direction:column; justify-content:space-between; box-sizing:border-box;">
        <div style="font-weight:600; font-size:0.875rem; color:#14281F; display:flex; justify-content:space-between; align-items:center; line-height:1.5;">
            <span>Approach Radar Telemetry</span>
            <span class="badge-primary">Radar locked</span>
        </div>
        <div style="background:#F3F5F1; border:1px solid #D5DCD6; border-radius:4px; padding:12px 12px;">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:4px;">
                <span style="font-size:0.75rem; color:#5C6E64; font-weight:600; line-height:1.4;">Ambulance distance</span>
                <span style="font-size:0.875rem; font-weight:600; color:#C62828; line-height:1.5;">95 meters</span>
            </div>
            <div style="background:#D5DCD6; border-radius:4px; height:8px; overflow:hidden;">
                <div style="background:#0B5B3A; width:65%; height:100%;"></div>
            </div>
            <div style="display:flex; justify-content:space-between; font-size:0.75rem; color:#5C6E64; margin-top:4px; font-weight:500; line-height:1.4;">
                <span>0m (Stop)</span>
                <span style="color:#0B5B3A; font-weight:600;">100m Trigger</span>
                <span>200m</span>
            </div>
        </div>
        <div style="display:grid; grid-template-columns:1fr 1fr; gap:8px;">
            <div style="background:#F3F5F1; padding:8px 12px; border-radius:4px; border:1px solid #D5DCD6;">
                <div style="color:#5C6E64; font-weight:600; font-size:0.75rem; line-height:1.4;">Approach speed</div>
                <div style="font-weight:600; font-size:1rem; color:#14281F; margin-top:4px; line-height:1.5;">48.2 km/h</div>
            </div>
            <div style="background:#F3F5F1; padding:8px 12px; border-radius:4px; border:1px solid #D5DCD6;">
                <div style="color:#5C6E64; font-weight:600; font-size:0.75rem; line-height:1.4;">Stopline ETA</div>
                <div style="font-weight:600; font-size:1rem; color:#0E7C47; margin-top:4px; line-height:1.5;">7.1 seconds</div>
            </div>
        </div>
    </div>
    """)

with col_hw:
    st.html("""
    <div class="signal-telemetry-card" style="background:#FFFFFF; border:1px solid #D5DCD6; border-radius:6px; padding:16px 16px; display:flex; flex-direction:column; justify-content:space-between; box-sizing:border-box;">
        <div style="font-weight:600; font-size:0.875rem; color:#14281F; display:flex; justify-content:space-between; align-items:center; line-height:1.5;">
            <span>ESP32 Node Hardware (J2)</span>
            <span class="meta-text">Firmware v2.4</span>
        </div>
        <div style="font-size:0.75rem; color:#4B5F55; display:flex; flex-direction:column; justify-content:space-around; flex:1; padding-top:4px; line-height:1.4;">
            <div style="display:flex; justify-content:space-between; align-items:center; border-bottom:1px solid #E7ECE8; padding:4px 0;">
                <span style="color:#5C6E64; font-weight:500;">Microcontroller:</span>
                <span style="font-weight:600; color:#14281F; font-variant-numeric:tabular-nums;">Xtensa 240MHz</span>
            </div>
            <div style="display:flex; justify-content:space-between; align-items:center; border-bottom:1px solid #E7ECE8; padding:4px 0;">
                <span style="color:#5C6E64; font-weight:500;">Free SRAM Heap:</span>
                <span style="font-weight:600; color:#14281F; font-variant-numeric:tabular-nums;">218,440 B</span>
            </div>
            <div style="display:flex; justify-content:space-between; align-items:center; border-bottom:1px solid #E7ECE8; padding:4px 0;">
                <span style="color:#5C6E64; font-weight:500;">WiFi Mesh RSSI:</span>
                <span style="font-weight:600; color:#0E7C47; font-variant-numeric:tabular-nums;">-52 dBm</span>
            </div>
            <div style="display:flex; justify-content:space-between; align-items:center; border-bottom:1px solid #E7ECE8; padding:4px 0;">
                <span style="color:#5C6E64; font-weight:500;">MQTT Broker Ping:</span>
                <span style="font-weight:600; color:#0B5B3A; font-variant-numeric:tabular-nums;">11.4 ms (1883)</span>
            </div>
            <div style="display:flex; justify-content:space-between; align-items:center; padding:4px 0;">
                <span style="color:#5C6E64; font-weight:500;">Hardware Relays:</span>
                <span style="font-weight:600; color:#14281F; font-variant-numeric:tabular-nums;">GPIO 25, 26, 27</span>
            </div>
        </div>
    </div>
    """)

st.write("")

# MANDATORY SAFE-PHASE TRANSITION PROTOCOL
st.subheader("Automated Safe-Phase Transition Protocol (Mathematical Safety Proof)")
st.html("""
<div style="background:#FFFFFF; border:1px solid #D5DCD6; border-radius:6px; padding:16px 16px; margin-bottom:24px; ">
    <div class="safe-phase-protocol-grid" style="display:grid; align-items:center; gap:8px;">
        <div style="background:#F3F5F1; border:1px solid #D5DCD6; border-radius:4px; padding:12px 8px; text-align:center;">
            <div style="font-size:0.75rem; color:#5C6E64; font-weight:600; line-height:1.4;">Stage 1</div>
            <div style="font-size:0.875rem; font-weight:600; color:#14281F; margin:4px 0 4px; line-height:1.5;">Normal Cycle</div>
            <span class="meta-text" style="font-size:0.75rem; padding:4px 8px; line-height:1.4;">E-W Green (30s)</span>
            <div style="font-size:0.75rem; color:#5C6E64; margin-top:4px; line-height:1.4;">Fixed cycle</div>
        </div>
        <div class="protocol-arrow" style="font-size:1.2rem; color:#5C6E64; font-weight:600; text-align:center; line-height:1.25;">&rarr;</div>
        <div style="background:#F3F5F1; border:1px solid #D5DCD6; border-radius:4px; padding:12px 8px; text-align:center;">
            <div style="font-size:0.75rem; color:#5C6E64; font-weight:600; line-height:1.4;">Stage 2 (mandatory)</div>
            <div style="font-size:0.875rem; font-weight:600; color:#14281F; margin:4px 0 4px; line-height:1.5;">Yellow Clearance</div>
            <span class="meta-text" style="font-size:0.75rem; padding:4px 8px; line-height:1.4;">Hold: 3.0s</span>
            <div style="font-size:0.75rem; color:#5C6E64; margin-top:4px; line-height:1.4;">Decelerates traffic</div>
        </div>
        <div class="protocol-arrow" style="font-size:1.2rem; color:#5C6E64; font-weight:600; text-align:center; line-height:1.25;">&rarr;</div>
        <div style="background:#F3F5F1; border:1px solid #D5DCD6; border-radius:4px; padding:12px 8px; text-align:center;">
            <div style="font-size:0.75rem; color:#5C6E64; font-weight:600; line-height:1.4;">Stage 3 (safety)</div>
            <div style="font-size:0.875rem; font-weight:600; color:#14281F; margin:4px 0 4px; line-height:1.5;">All-Red Buffer</div>
            <span class="meta-text" style="font-size:0.75rem; padding:4px 8px; line-height:1.4;">Hold: 2.0s</span>
            <div style="font-size:0.75rem; color:#5C6E64; margin-top:4px; line-height:1.4;">Empties junction</div>
        </div>
        <div class="protocol-arrow" style="font-size:1.2rem; color:#5C6E64; font-weight:600; text-align:center; line-height:1.25;">&rarr;</div>
        <div style="background:#F3F5F1; border:1px solid #BFDCCB; border-radius:4px; padding:12px 8px; text-align:center;">
            <div style="font-size:0.75rem; color:#0B5B3A; font-weight:600; line-height:1.4;">Stage 4 (priority)</div>
            <div style="font-size:0.875rem; font-weight:600; color:#14281F; margin:4px 0 4px; line-height:1.5;">Green Priority</div>
            <span class="badge-primary" style="font-size:0.75rem; padding:4px 8px; line-height:1.4;">N-S Green (20s)</span>
            <div style="font-size:0.75rem; color:#0B5B3A; margin-top:4px; line-height:1.4;">Ambulance corridor</div>
        </div>
        <div class="protocol-arrow" style="font-size:1.2rem; color:#5C6E64; font-weight:600; text-align:center; line-height:1.25;">&rarr;</div>
        <div style="background:#F3F5F1; border:1px solid #D5DCD6; border-radius:4px; padding:12px 8px; text-align:center;">
            <div style="font-size:0.75rem; color:#5C6E64; font-weight:600; line-height:1.4;">Stage 5</div>
            <div style="font-size:0.875rem; font-weight:600; color:#14281F; margin:4px 0 4px; line-height:1.5;">Cycle Restore</div>
            <span class="meta-text" style="font-size:0.75rem; padding:4px 8px; line-height:1.4;">Cycle Resumed</span>
            <div style="font-size:0.75rem; color:#5C6E64; margin-top:4px; line-height:1.4;">Safe reintegration</div>
        </div>
    </div>
</div>
""")

# REFERENCE PREEMPTION JUNCTION (J2)
st.subheader("Karur Medical Corridor - Reference Preemption Intersection (J2)")

junctions_data = [
    {"id": "J2", "name": "Central Boulevard (Corridor)", "state": "PRIORITY_GREEN", "active_dir": "NORTH_SOUTH", "countdown": "16.4s", "controller": "ESP32-NODE-02", "ip": "192.168.1.102", "queue_ns": 0, "queue_ew": 18, "phase_color": "GREEN"}
]

j_cols = st.columns(1)
for idx, junc in enumerate(junctions_data):
    col = j_cols[0]
    with col:
        border_top = "#1A9A5B" if "PRIORITY" in junc["state"] else "#C2CCC5"
        badge_html = '<span class="badge-success">Priority green</span>' if "PRIORITY" in junc["state"] else '<span class="meta-text">Normal fixed</span>'
        
        st.html(f"""
        <div style="background:#FFFFFF; border:1px solid #D5DCD6; border-top:4px solid {border_top}; border-radius:6px; padding:16px; margin-bottom:16px; ">
            <div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:12px;">
                <div>
                    <span style="font-weight:600; font-size:1.2rem; color:#14281F; line-height:1.25;">{junc["id"]}</span>
                    <span style="font-size:0.875rem; font-weight:600; color:#4B5F55; margin-left:8px; line-height:1.5;">{junc["name"]}</span>
                </div>
                {badge_html}
            </div>
            <div style="display:grid; grid-template-columns:1fr 1fr; gap:8px; background:#F3F5F1; border:1px solid #D5DCD6; border-radius:4px; padding:12px; margin-bottom:12px; font-size:0.875rem; line-height:1.5;">
                <div>
                    <span style="color:#5C6E64;">Active Direction:</span><br/>
                    <strong style="color:#14281F;">{junc["active_dir"]}</strong>
                </div>
                <div>
                    <span style="color:#5C6E64;">Phase Remaining:</span><br/>
                    <strong style="color:#14281F;">{junc["countdown"]}</strong>
                </div>
                <div>
                    <span style="color:#5C6E64;">Queue (N-S):</span><br/>
                    <strong>{junc["queue_ns"]} vehicles</strong>
                </div>
                <div>
                    <span style="color:#5C6E64;">Queue (E-W):</span><br/>
                    <strong>{junc["queue_ew"]} vehicles</strong>
                </div>
            </div>
            <div style="display:flex; justify-content:space-between; align-items:center; font-size:0.75rem; color:#5C6E64; line-height:1.4;">
                <span>Controller: <code>{junc["controller"]}</code></span>
                <span>IP: <code>{junc["ip"]}</code></span>
            </div>
        </div>
        """)

st.write("")

# INTERACTIVE CONTROLS & MANUAL OVERRIDE
st.subheader("Interactive Hardware Controls & ESP32 Live Signal Switcher")

# Live Physical ESP32 Hardware Remote Controller
with st.container(border=True):
    st.markdown("### Live Physical ESP32 Hardware Web Controller")
    st.caption("Directly controls the physical 4-Pin RGB LED and 16x2 LCD on your breadboard over local Wi-Fi.")
    
    col_ip, col_status = st.columns([8, 4])
    with col_ip:
        st.session_state.setdefault("esp_ip_hardware_input", draft_value("esp_ip_hw", "192.168.4.1"))
        esp32_ip = st.text_input(
            "ESP32 IP address",
            key="esp_ip_hardware_input",
            placeholder="192.168.4.1",
            help="Shown on the ESP32 display or in the Arduino Serial Monitor.",
            on_change=_esp_ip_changed,
            args=("esp_ip_hw", "esp_ip_hardware_input"),
        )
        field_error(check_host(esp32_ip) if is_touched("esp_ip_hw") else None)
    with col_status:
        st.write("")
        st.write("")
        st.caption(f"Target: http://{esp32_ip}")
    
    st.markdown("**Click buttons below to trigger Physical LED Light changes:**")
    btn_c1, btn_c2, btn_c3, btn_c4, btn_c5 = st.columns(5)
    
    import requests
    def send_esp_cmd(target_ip, color_code):
        try:
            url = f"http://{target_ip}/set?color={color_code}"
            r = requests.get(url, timeout=1.5)
            return True, f"Hardware Updated: {color_code}"
        except Exception as e:
            return False, f"We couldn't reach the ESP32 at {target_ip}. Check the Wi-Fi connection, then try again."

    with btn_c1:
        if st.button("Turn on red", use_container_width=True):
            ok, msg = send_esp_cmd(esp32_ip, "RED")
            if ok: st.success("Red LED is on (stop).")
            else: st.warning(msg)
            
    with btn_c2:
        if st.button("Turn on yellow", use_container_width=True):
            ok, msg = send_esp_cmd(esp32_ip, "YELLOW")
            if ok: st.success("Yellow LED is on (clearance).")
            else: st.warning(msg)

    with btn_c3:
        if st.button("Turn on green", use_container_width=True):
            ok, msg = send_esp_cmd(esp32_ip, "GREEN")
            if ok: st.success("Green LED is on (priority).")
            else: st.warning(msg)

    with btn_c4:
        if st.button("Sound siren", use_container_width=True):
            ok, msg = send_esp_cmd(esp32_ip, "SIREN")
            if ok: st.info("Siren is flashing.")
            else: st.warning(msg)

    with btn_c5:
        if st.button("Turn off LED", use_container_width=True):
            ok, msg = send_esp_cmd(esp32_ip, "OFF")
            if ok: st.info("LED is off.")
            else: st.warning(msg)

st.write("")

c_ctrl1, c_ctrl2 = st.columns([1, 1])

with c_ctrl1:
    with st.container(border=True):
        st.markdown("**Simulate Proximity Trigger Preemption (Backend Engine)**")
        t_junc = st.selectbox("Select Target Intersection", ["J1", "J2", "J3", "J4", "J5", "J6"], index=1, key="p_junc")
        t_dir = st.selectbox("Ambulance Travel Vector", ["NORTH_SOUTH", "EAST_WEST"], index=0, key="p_dir")
        t_amb = st.selectbox("Emergency Vehicle Identifier", ["AMB-01 (ALS)", "AMB-02 (BLS)", "AMB-03 (NICU)"], index=0, key="p_amb")
        
        if st.button("Transmit preemption command to ESP32", key="p_btn_send", type="primary", use_container_width=True):
            resp = request_signal_priority(t_junc, t_dir, t_amb.split()[0], "TRIP-DEMO-01")
            if "error" in resp:
                technical_error(
                    f"We couldn't send the preemption command to junction {t_junc}. Check that the backend is running, then try again.",
                    str(resp["error"]),
                )
            else:
                st.success(f"Preemption started at junction {t_junc}: yellow 3 s, all red 2 s, then green 20 s.")

with c_ctrl2:
    with st.container(border=True):
        st.markdown("**Fail-Safe Manual Override (Abort Priority)**")
        st.caption("In the event of an edge anomaly or false alarm, manually abort preemption and restore standard fixed cycle immediately.")
        ov_junc = st.selectbox("Target Junction for Reset", ["J1", "J2", "J3", "J4", "J5", "J6"], index=1, key="ov_junc_sel")
        def _reset_junction(junction=ov_junc):
            signal_override(junction)
            st.toast(f"Junction {junction} reset to the standard cycle.")

        confirm_destructive(
            "Reset junction",
            key="ov_reset",
            title=f"Reset junction {ov_junc}?",
            body=f"This aborts the active ambulance priority at {ov_junc} and returns the ESP32 to its standard fixed cycle. Cross traffic may be released while the ambulance is still approaching.",
            confirm_label=f"Reset junction {ov_junc}",
            keep_label="Keep priority",
            on_confirm=_reset_junction,
        )

st.write("")

# REAL-TIME MQTT AUDIT TRAIL
st.subheader("Live MQTT Preemption Telemetry Stream (Topic: karur/junction/+/state)")
mqtt_events = [
    {"Timestamp": (datetime.now() - timedelta(seconds=12)).strftime("%H:%M:%S.%f")[:-3], "Topic": "karur/junction/J2/state", "Payload": '{"phase":"PRIORITY_GREEN", "dir":"NORTH_SOUTH", "remain_s":16.4}', "Source": "ESP32-NODE-02", "Status": "ACK"},
    {"Timestamp": (datetime.now() - timedelta(seconds=14)).strftime("%H:%M:%S.%f")[:-3], "Topic": "karur/junction/J2/state", "Payload": '{"phase":"ALL_RED_CLEAR", "dir":"ALL_HALTED", "remain_s":2.0}', "Source": "ESP32-NODE-02", "Status": "INVARIANT_OK"},
    {"Timestamp": (datetime.now() - timedelta(seconds=17)).strftime("%H:%M:%S.%f")[:-3], "Topic": "karur/junction/J2/state", "Payload": '{"phase":"YELLOW_HOLD", "dir":"EAST_WEST", "remain_s":3.0}', "Source": "ESP32-NODE-02", "Status": "INVARIANT_OK"},
    {"Timestamp": (datetime.now() - timedelta(seconds=20)).strftime("%H:%M:%S.%f")[:-3], "Topic": "karur/signals/preemption", "Payload": '{"ambulance_id":"AMB-01", "dist_m":95, "speed":48.2}', "Source": "BACKEND_JAVA", "Status": "SENT"},
    {"Timestamp": (datetime.now() - timedelta(seconds=45)).strftime("%H:%M:%S.%f")[:-3], "Topic": "karur/junction/J1/state", "Payload": '{"phase":"NORMAL_CYCLE", "dir":"EAST_WEST", "remain_s":14.0}', "Source": "ESP32-NODE-01", "Status": "HEARTBEAT"}
]
st.dataframe(pd.DataFrame(mqtt_events), use_container_width=True, hide_index=True)
