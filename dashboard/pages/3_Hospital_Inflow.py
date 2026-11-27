import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta

from components.icons import (
    render_sidebar_badge,
    GLOBAL_LIGHT_THEME_CSS,
    render_header,
    render_metric_card,
    SVG_HOSPITAL,
    SVG_AMBULANCE,
    SVG_ALERT,
    SVG_CHECK,
    SVG_CLOCK,
    SVG_SHIELD
)
from components.api_client import get_hospitals, get_trips, get_ambulances
from components.map_utils import KARUR_DISTRICT_HOSPITALS, create_network_map
from streamlit_folium import st_folium

st.set_page_config(
    page_title="Hospital Inflow & Trauma Console",
    page_icon="H",
    layout="wide",
    initial_sidebar_state="auto"
)

st.markdown(GLOBAL_LIGHT_THEME_CSS, unsafe_allow_html=True)

st.markdown(
    render_header(
        "Hospital Inflow & Emergency Trauma Console",
        "Inbound ambulance telemetry, triage classification and trauma team readiness for the Karur medical district.",
        SVG_HOSPITAL
    ),
    unsafe_allow_html=True
)

from components.icons import render_skeleton
_skeleton = st.empty()
_skeleton.markdown(render_skeleton(4, height=120), unsafe_allow_html=True)

# Fetch data from backend or fallback to demo state
hospitals = get_hospitals()
if not hospitals:
    hospitals = [
        {"id": "HOSP-01", "name": "Karur District General Hospital", "address": "Junction 6, Medical District", "trauma_bays": 4, "icu_beds": 8},
        {"id": "HOSP-02", "name": "Kauvery Emergency Care Center", "address": "North Bypass Road", "trauma_bays": 2, "icu_beds": 4},
        {"id": "HOSP-03", "name": "Apollo Specialty Trauma Unit", "address": "South Ring Road", "trauma_bays": 3, "icu_beds": 6}
    ]

trips = get_trips()
ambulances = get_ambulances()

_skeleton.empty()

# Top Controls Bar
col_hosp, col_refresh, col_alert = st.columns([3, 1, 2])
with col_hosp:
    selected_hosp_id = st.selectbox(
        "Target Receiving Facility",
        options=[h["id"] for h in hospitals],
        format_func=lambda hid: next((h["name"] for h in hospitals if h["id"] == hid), hid)
    )

with col_refresh:
    st.write("")
    st.write("")
    if st.button("Refresh telemetry"):
        st.rerun()

with col_alert:
    st.markdown("""
    <div style="background:#E3F0E8; border:1px solid #BFDCCB; border-radius:4px; padding:12px 16px; margin-top:16px; display:flex; align-items:center; gap:8px;">
        <span class="badge-primary">Standby alert</span>
        <span style="font-size:0.875rem; color:#0B5B3A; font-weight:500; line-height:1.5;">Trauma Bay 1 Reserved for Inbound AMB-01</span>
    </div>
    """, unsafe_allow_html=True)

st.write("")

# Capacity & Readiness Metric Cards
m1, m2, m3, m4 = st.columns(4)
with m1:
    st.markdown(render_metric_card("Inbound Ambulances", "2 Units", "1 Critical / 1 Urgent", "danger"), unsafe_allow_html=True)
with m2:
    st.markdown(render_metric_card("Trauma Bays Available", "2 / 4", "Bay 1 reserved, Bay 2 prepped", "warning"), unsafe_allow_html=True)
with m3:
    st.markdown(render_metric_card("ICU Bed Capacity", "5 Available", "3 Reserved for surgery transition", "success"), unsafe_allow_html=True)
with m4:
    st.markdown(render_metric_card("OR / Surgical Status", "OR-1 Ready", "Cardiothoracic team paged", "primary"), unsafe_allow_html=True)

st.write("")

# Inbound Transports Section
col_left, col_right = st.columns([7, 5])

with col_left:
    st.subheader("Active Inbound Telemetry")
    
    # Ambulance 1: Critical Code Red
    with st.container():
        st.markdown("""
        <div style="background:#FFFFFF; border:1px solid #D5DCD6; border-radius:6px; padding:16px; margin-bottom:16px; ">
            <div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:12px;">
                <div>
                    <span class="badge-danger">Code red: critical</span>
                    <span style="font-size:1.2rem; font-weight:600; color:#14281F; margin-left:8px; line-height:1.25;">AMB-01 (Advanced Life Support)</span>
                </div>
                <div style="text-align:right;">
                    <div style="font-size:1.2rem; font-weight:600; color:#C62828; line-height:1.25;">ETA: 4.1 min</div>
                    <div style="font-size:0.875rem; color:#5C6E64; line-height:1.5;">Distance 1.85 km, speed 42 km/h</div>
                </div>
            </div>
            <div style="display:grid; grid-template-columns:repeat(4, 1fr); gap:12px; background:#F3F5F1; border:1px solid #D5DCD6; border-radius:4px; padding:12px; margin-bottom:16px;">
                <div>
                    <div style="font-size:0.75rem; color:#5C6E64; font-weight:600; line-height:1.4;">Heart rate</div>
                    <div style="font-size:1.2rem; font-weight:600; color:#C62828; line-height:1.25;">122 bpm</div>
                </div>
                <div>
                    <div style="font-size:0.75rem; color:#5C6E64; font-weight:600; line-height:1.4;">Blood pressure</div>
                    <div style="font-size:1.2rem; font-weight:600; color:#14281F; line-height:1.25;">92 / 58 mmHg</div>
                </div>
                <div>
                    <div style="font-size:0.75rem; color:#5C6E64; font-weight:600; line-height:1.4;">Oxygen saturation</div>
                    <div style="font-size:1.2rem; font-weight:600; color:#8F5200; line-height:1.25;">91 % SpO2</div>
                </div>
                <div>
                    <div style="font-size:0.75rem; color:#5C6E64; font-weight:600; line-height:1.4;">Glasgow coma scale</div>
                    <div style="font-size:1.2rem; font-weight:600; color:#14281F; line-height:1.25;">GCS 10 (Moderate)</div>
                </div>
            </div>
            <div style="display:flex; justify-content:space-between; align-items:center; font-size:0.875rem; color:#4B5F55; line-height:1.5;">
                <div>Route Corridor: <b>S &rarr; J1 &rarr; J2 &rarr; J4 &rarr; J6 (Hospital Gate)</b></div>
                <div>Preemption: <b>J2 Green Cleared (95m away)</b></div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Live Lead II Cardiac Rhythm Waveform
        ecg_x = list(range(100))
        ecg_y = [0] * 100
        for i in range(10, 100, 20):
            ecg_y[i] = 0.2
            ecg_y[i+1] = -0.3
            ecg_y[i+2] = 1.8   # R wave peak
            ecg_y[i+3] = -0.6  # S wave
            ecg_y[i+4] = 0.4   # T wave
        fig_ecg = px.line(x=ecg_x, y=ecg_y)
        fig_ecg.update_traces(line_color="#C62828", line_width=2)
        fig_ecg.update_layout(
            height=130, margin=dict(l=16, r=16, t=8, b=8),
            xaxis_visible=False, yaxis_visible=False,
            plot_bgcolor="#FFF6F4", paper_bgcolor="#FFF6F4"
        )
        st.markdown("#### Lead II continuous cardiac rhythm (AMB-01 telemetry stream)")
        st.plotly_chart(fig_ecg, use_container_width=True)
        
        btn_c1, btn_c2, btn_c3 = st.columns(3)
        with btn_c1:
            if st.button("Confirm trauma bay 1 prep", key="prep_tb1"):
                st.success("Trauma Bay 1 status updated to READY. Airway and IV crash carts deployed.")
        with btn_c2:
            if st.button("Page on-call neurosurgeon", key="page_neuro"):
                st.info("Emergency pager alert dispatched to Dr. R. Sundaram (Neurotrauma).")
        with btn_c3:
            if st.button("Request blood bank crossmatch", key="req_blood"):
                st.warning("4 Units O-Negative whole blood requested at Blood Bank.")

    st.write("")

    # Ambulance 2: Code Yellow
    with st.container():
        st.markdown("""
        <div style="background:#FFFFFF; border:1px solid #D5DCD6; border-radius:6px; padding:16px; margin-bottom:16px; ">
            <div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:12px;">
                <div>
                    <span class="badge-warning">Code yellow: urgent</span>
                    <span style="font-size:1.2rem; font-weight:600; color:#14281F; margin-left:8px; line-height:1.25;">AMB-02 (Basic Life Support)</span>
                </div>
                <div style="text-align:right;">
                    <div style="font-size:1.2rem; font-weight:600; color:#8F5200; line-height:1.25;">ETA: 11.4 min</div>
                    <div style="font-size:0.875rem; color:#5C6E64; line-height:1.5;">Distance 4.80 km, speed 38 km/h</div>
                </div>
            </div>
            <div style="display:grid; grid-template-columns:repeat(4, 1fr); gap:12px; background:#F3F5F1; border:1px solid #D5DCD6; border-radius:4px; padding:12px; margin-bottom:16px;">
                <div>
                    <div style="font-size:0.75rem; color:#5C6E64; font-weight:600; line-height:1.4;">Heart rate</div>
                    <div style="font-size:1.2rem; font-weight:600; color:#14281F; line-height:1.25;">86 bpm</div>
                </div>
                <div>
                    <div style="font-size:0.75rem; color:#5C6E64; font-weight:600; line-height:1.4;">Blood pressure</div>
                    <div style="font-size:1.2rem; font-weight:600; color:#14281F; line-height:1.25;">128 / 82 mmHg</div>
                </div>
                <div>
                    <div style="font-size:0.75rem; color:#5C6E64; font-weight:600; line-height:1.4;">Oxygen saturation</div>
                    <div style="font-size:1.2rem; font-weight:600; color:#0E7C47; line-height:1.25;">97 % SpO2</div>
                </div>
                <div>
                    <div style="font-size:0.75rem; color:#5C6E64; font-weight:600; line-height:1.4;">Classification</div>
                    <div style="font-size:1.2rem; font-weight:600; color:#14281F; line-height:1.25;">Closed Fracture</div>
                </div>
            </div>
            <div style="display:flex; justify-content:space-between; align-items:center; font-size:0.875rem; color:#4B5F55; line-height:1.5;">
                <div>Route Corridor: <b>East Arterial &rarr; Ring Road &rarr; J6</b></div>
                <div>Preemption: <b>Scheduled at J5 (in 6 min)</b></div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        btn_y1, btn_y2 = st.columns(2)
        with btn_y1:
            if st.button("Assign ER examination bed 3", key="assign_bed3"):
                st.success("ER Examination Bed 3 allocated to AMB-02.")
        with btn_y2:
            if st.button("Notify orthopedics duty registrar", key="notify_ortho"):
                st.info("Orthopedic duty team alerted.")

with col_right:
    st.subheader("Trauma Team Readiness Checklist")
    with st.container():
        st.markdown("""
        <div style="background:#FFFFFF; border:1px solid #D5DCD6; border-radius:6px; padding:16px; margin-bottom:16px;">
            <div style="font-size:0.875rem; font-weight:600; color:#14281F; margin-bottom:12px; line-height:1.5;">Protocol 4-A: Acute Severe Trauma Inflow</div>
        """, unsafe_allow_html=True)
        
        st.checkbox("Emergency Physician present at bay", value=True)
        st.checkbox("Airway / Intubation tray verified", value=True)
        st.checkbox("Rapid blood infuser primed", value=True)
        st.checkbox("Chest tube insertion kit staged", value=False)
        st.checkbox("Portable X-Ray technician alerted", value=True)
        st.checkbox("CT Scanner held in clear state", value=True)
        
        st.markdown("</div>", unsafe_allow_html=True)

    st.subheader("Inflow Projection (Next 45 Mins)")
    # Plotly timeline of projected arrivals
    now = datetime.now()
    arrival_df = pd.DataFrame([
        {"Ambulance": "AMB-01 (Code Red)", "Time": now + timedelta(minutes=4), "Severity": "Critical", "Minutes": 4.1},
        {"Ambulance": "AMB-02 (Code Yellow)", "Time": now + timedelta(minutes=11), "Severity": "Urgent", "Minutes": 11.4},
        {"Ambulance": "AMB-04 (Routine Transfer)", "Time": now + timedelta(minutes=28), "Severity": "Stable", "Minutes": 28.0},
        {"Ambulance": "AMB-07 (Dialysis Transport)", "Time": now + timedelta(minutes=40), "Severity": "Routine", "Minutes": 40.0}
    ])
    
    fig = px.bar(
        arrival_df,
        x="Ambulance",
        y="Minutes",
        color="Severity",
        color_discrete_map={
            "Critical": "#D93A2B",
            "Urgent": "#F2A900",
            "Stable": "#0B5B3A",
            "Routine": "#5C6E64"
        },
        text="Minutes"
    )
    fig.update_layout(
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(family="Barlow, sans-serif", color="#14281F"),
        margin=dict(l=16, r=16, t=16, b=16),
        height=260,
        xaxis_title="",
        yaxis_title="Minutes to Arrival"
    )
    fig.update_traces(texttemplate='%{text:.1f}m', textposition='outside')
    st.markdown("#### Projected arrival timeline (minutes remaining)")
    st.plotly_chart(fig, use_container_width=True)

st.divider()

# ============================================================================
# KARUR DISTRICT HEALTHCARE GIS & HOSPITAL DIRECTORY MAP
# ============================================================================
st.subheader("Karur District Healthcare Facilities & Emergency GIS Map")
st.markdown(
    "<div style='font-size:0.875rem; color:#4B5F55; margin-bottom:12px; line-height:1.6;'>"
    "<b>Karur District healthcare facilities only.</b> "
    "<span style='white-space:nowrap;'><span style='display:inline-block; width:8px; height:8px; border-radius:50%; background:#D33D2A; margin:0 4px 0 0;'></span>Govt medical college and hospitals</span>&nbsp;&nbsp;"
    "<span style='white-space:nowrap;'><span style='display:inline-block; width:8px; height:8px; border-radius:50%; background:#38AADD; margin:0 4px 0 0;'></span>Private multispeciality</span>&nbsp;&nbsp;"
    "<span style='white-space:nowrap;'><span style='display:inline-block; width:8px; height:8px; border-radius:50%; background:#72B026; margin:0 4px 0 0;'></span>Primary health centres</span>&nbsp;&nbsp;"
    "<span style='white-space:nowrap;'><span style='display:inline-block; width:8px; height:8px; border-radius:50%; background:#D252B9; margin:0 4px 0 0;'></span>Speciality clinics</span>"
    "</div>",
    unsafe_allow_html=True
)

c_filter1, c_filter2 = st.columns([4, 6])
with c_filter1:
    hosp_type_selected = st.selectbox(
        "Filter Facility Category:",
        ["All Karur Facilities", "Govt Medical College", "Govt Hospital", "Private Multispeciality", "Clinic & Nursing Home", "Primary Health Centre (PHC/UPHC)"],
        index=0,
        key="inflow_hosp_filter"
    )

with c_filter2:
    # Summary Metrics across filtered facilities
    filter_val = None if "All" in hosp_type_selected else hosp_type_selected
    filtered_list = [h for h in KARUR_DISTRICT_HOSPITALS if (filter_val is None or h["category"] == filter_val)]
    tot_beds = sum(h["beds"] for h in filtered_list)
    tot_icu = sum(h["icu_beds"] for h in filtered_list)
    tot_bays = sum(h["trauma_bays"] for h in filtered_list)

    st.markdown(f"""
    <div style='display:flex; gap:16px; background:#F3F5F1; border:1px solid #D5DCD6; border-radius:4px; padding:12px 16px; margin-top:4px;'>
        <div><span style='font-size:0.75rem; color:#5C6E64; font-weight:600; line-height:1.4;'>Facilities</span><br><b style='color:#14281F; font-size:1.2rem; line-height:1.25;'>{len(filtered_list)} Units</b></div>
        <div><span style='font-size:0.75rem; color:#5C6E64; font-weight:600; line-height:1.4;'>Total beds</span><br><b style='color:#0B5B3A; font-size:1.2rem; line-height:1.25;'>{tot_beds:,}</b></div>
        <div><span style='font-size:0.75rem; color:#5C6E64; font-weight:600; line-height:1.4;'>ICU capacity</span><br><b style='color:#C62828; font-size:1.2rem; line-height:1.25;'>{tot_icu}</b></div>
        <div><span style='font-size:0.75rem; color:#5C6E64; font-weight:600; line-height:1.4;'>Trauma bays</span><br><b style='color:#8F5200; font-size:1.2rem; line-height:1.25;'>{tot_bays}</b></div>
    </div>
    """, unsafe_allow_html=True)

# Render the Karur District Map
karur_map = create_network_map(
    active_route="Route B",
    ambulance_pos=[10.9620, 78.0820],
    show_hospitals=True,
    category_filter=filter_val,
    zoom_start=12
)
st_folium(karur_map, width=None, height=450, returned_objects=[])

# Directory of Karur District Healthcare Facilities
with st.expander("View Complete Karur District Healthcare Directory (20 Facilities With Emergency Contacts)"):
    hosp_df = pd.DataFrame([
        {
            "Facility Name": h["name"],
            "Category": h["category"],
            "Beds": h["beds"],
            "ICU Beds": h["icu_beds"],
            "Trauma Bays": h["trauma_bays"],
            "Emergency Contact": h["ambulance_contact"],
            "Blood Bank": h["blood_bank"],
            "Address": h["address"]
        } for h in filtered_list
    ])
    st.dataframe(hosp_df, use_container_width=True, hide_index=True)

st.divider()

# Hospital Inflow Audit Log
st.subheader("Hospital Gate & Inflow Telemetry Log")
log_data = [
    {"Timestamp": (datetime.now() - timedelta(minutes=1, seconds=10)).strftime("%H:%M:%S"), "Event": "AMB-01 Telemetry Heartbeat", "Details": "Vitals stable, SpO2 91%, ETA 4.1 min", "Severity": "INFO"},
    {"Timestamp": (datetime.now() - timedelta(minutes=2, seconds=45)).strftime("%H:%M:%S"), "Event": "Signal Preemption Granted", "Details": "Junction J2 switched to Green Priority", "Severity": "SUCCESS"},
    {"Timestamp": (datetime.now() - timedelta(minutes=5, seconds=0)).strftime("%H:%M:%S"), "Event": "Trauma Bay 1 Reserved", "Details": "Assigned to AMB-01 by Dispatch Console", "Severity": "NOTICE"},
    {"Timestamp": (datetime.now() - timedelta(minutes=8, seconds=15)).strftime("%H:%M:%S"), "Event": "Dispatch Incident Initiated", "Details": "Trip TRIP-DEMO-01 created with Code Red status", "Severity": "ALERT"}
]
st.dataframe(pd.DataFrame(log_data), use_container_width=True, hide_index=True)
# Karur Healthcare Inflow Telemetry Map Verified

