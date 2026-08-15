import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from src.validation.grid_validator import validate_rainfall_against_grid
from src.validation.cyclone_validator import validate_cyclone_landfall

# Page Configuration for Rich Aesthetics
st.set_page_config(
    page_title="MEGH-VAANI - Hydro-Meteorological Validation Dashboard",
    page_icon="🌧️",
    layout="wide"
)

# Custom Sleek Dark/Light Modern Theme Styling
st.markdown("""
<style>
    .main-header {
        font-size:2.8rem !important;
        font-weight: 700;
        background: linear-gradient(135deg, #3f51b5, #00bcd4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size:1.2rem;
        color: #757575;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f5f7fa;
        border-radius: 10px;
        padding: 1.5rem;
        border-left: 5px solid #00bcd4;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
        margin-bottom: 1rem;
    }
    .metric-title {
        font-size: 0.9rem;
        color: #616161;
        text-transform: uppercase;
        font-weight: 600;
    }
    .metric-value {
        font-size: 2rem;
        font-weight: 700;
        color: #212121;
    }
</style>
""", unsafe_style_html=True)

# App Title
st.markdown('<div class="main-header">🌧️ MEGH-VAANI</div>', unsafe_style_html=True)
st.markdown('<div class="sub-header">Automated Extraction & Hydro-Meteorological Validation of Historical IMD Archives</div>', unsafe_style_html=True)

# Sidebar configurations
st.sidebar.header("📁 Navigation & Settings")
selected_hazard = st.sidebar.selectbox(
    "Filter by Hazard Type",
    ["All Hazards", "Tropical Cyclone", "Heavy Rainfall"]
)

# Mock Extracted Events Database
sample_events = [
    {
        "event_id": "IMD_1999_CYCLONE_000",
        "hazard_category": "Tropical Cyclone",
        "temporal_scope": {"start_date": "1999-10-29", "end_date": "1999-10-29"},
        "spatial_scope": {
            "state_verbatim": "Odisha",
            "districts_verbatim": ["Kendrapara"],
            "normalized_lgd_codes": [381],
            "geospatial_bounds": {"centroid_lat": 20.50, "centroid_lon": 86.42}
        },
        "meteorological_attributes": {
            "peak_wind_speed_kmh": 259.2,
            "max_24h_rainfall_mm": 400.0,
            "minimum_pressure_hpa": 912.0
        },
        "impact_metrics": {
            "human_fatalities": 9885,
            "animal_fatalities": 12000,
            "infrastructure_loss_description": "Total destruction of Paradip port, coastal communication lines flattened."
        },
        "source_text": (
            "A severe cyclonic storm crossed the Odisha coast near Paradip on 29th October 1999. "
            "It generated maximum sustained winds of 140 knots and caused heavy rainfall exceeding 400 mm in Kendrapara, "
            "resulting in 9,885 human fatalities."
        ),
        "char_start": 0,
        "char_end": 196
    },
    {
        "event_id": "IMD_1998_CYCLONE_001",
        "hazard_category": "Tropical Cyclone",
        "temporal_scope": {"start_date": "1998-06-04", "end_date": "1998-06-10"},
        "spatial_scope": {
            "state_verbatim": "Gujarat",
            "districts_verbatim": ["Kachchh", "Jamnagar", "Rajkot"],
            "normalized_lgd_codes": [472, 477, 479],
            "geospatial_bounds": {"centroid_lat": 22.47, "centroid_lon": 70.06}
        },
        "meteorological_attributes": {
            "peak_wind_speed_kmh": 165.0,
            "max_24h_rainfall_mm": 320.0,
            "minimum_pressure_hpa": 958.0
        },
        "impact_metrics": {
            "human_fatalities": 1173,
            "animal_fatalities": 10618,
            "infrastructure_loss_description": "Extensive damage to Kandla port infrastructure and coastal telecommunication towers."
        },
        "source_text": (
            "During 4-10 June 1998, a very severe cyclonic storm hammered coastal Gujarat. "
            "Extensive damage was recorded in Kandla port infrastructure. "
            "Verbatim reports state the storm hit Kachchh, Jamnagar, and Rajkot with winds of 165 km/h."
        ),
        "char_start": 0,
        "char_end": 218
    }
]

# Filtering Events
filtered = [e for e in sample_events if selected_hazard == "All Hazards" or e["hazard_category"] == selected_hazard]

# Split Layout
col1, col2 = st.columns([2, 3])

with col1:
    st.subheader("📝 Extracted Historical Text Records")
    for event in filtered:
        with st.expander(f"🔴 {event['event_id']} - {event['hazard_category']} ({event['temporal_scope']['start_date']})"):
            st.markdown(f"**Verbatim Source Highlight:**")
            
            # Simulated langextract HTML grounding view
            highlighted_text = (
                f"<div style='background-color:#fff3cd; padding:10px; border-left:4px solid #ffc107; font-family:monospace;'>"
                f"{event['source_text']}"
                f"</div>"
            )
            st.markdown(highlighted_text, unsafe_style_html=True)
            
            st.markdown(f"**Districts Extracted:** {', '.join(event['spatial_scope']['districts_verbatim'])}")
            st.markdown(f"**Fatalities Reported:** 👤 {event['impact_metrics']['human_fatalities']} | 🐄 {event['impact_metrics']['animal_fatalities']}")
            
            if st.button("Run Ground-Truth Grid Slicing", key=f"btn_{event['event_id']}"):
                st.session_state["active_val_event"] = event

with col2:
    st.subheader("🛰️ Observational Validation Engine")
    
    active_event = st.session_state.get("active_val_event")
    
    if not active_event:
        st.info("Select an event from the list on the left and click 'Run Ground-Truth Grid Slicing' to execute physical verification.")
    else:
        st.markdown(f"### Verification Dashboard: {active_event['event_id']}")
        
        # Execute validation routines
        if active_event["hazard_category"] == "Tropical Cyclone":
            val_results = validate_cyclone_landfall(active_event)
            
            st.markdown("#### RSMC Best Track Displacement Check")
            
            c_val1, c_val2, c_val3 = st.columns(3)
            with c_val1:
                st.markdown(
                    f"<div class='metric-card'>"
                    f"<div class='metric-title'>Haversine Offset</div>"
                    f"<div class='metric-value'>{val_results['haversine_displacement_km']} km</div>"
                    f"</div>",
                    unsafe_style_html=True
                )
            with c_val2:
                status_color = "🟢 VALIDATED" if val_results["is_validated"] else "🔴 UNVERIFIED"
                st.markdown(
                    f"<div class='metric-card'>"
                    f"<div class='metric-title'>Validation Status</div>"
                    f"<div class='metric-value'>{status_color}</div>"
                    f"</div>",
                    unsafe_style_html=True
                )
            with c_val3:
                st.markdown(
                    f"<div class='metric-card'>"
                    f"<div class='metric-title'>Confidence Score</div>"
                    f"<div class='metric-value'>{int(val_results['validation_confidence']*100)}%</div>"
                    f"</div>",
                    unsafe_style_html=True
                )
                
            st.write(f"Matched track record: **{val_results['matched_track_name']}**")
            
        else:
            val_results = validate_rainfall_against_grid(active_event)
            
            st.markdown("#### IMD 0.25° Gridded Rainfall Check")
            
            c_val1, c_val2, c_val3 = st.columns(3)
            with c_val1:
                st.markdown(
                    f"<div class='metric-card'>"
                    f"<div class='metric-title'>Peak In-Situ Rain</div>"
                    f"<div class='metric-value'>{val_results['observed_peak_rainfall_mm']} mm</div>"
                    f"</div>",
                    unsafe_style_html=True
                )
            with c_val2:
                status_color = "🟢 VALIDATED" if val_results["is_validated"] else "🔴 UNVERIFIED"
                st.markdown(
                    f"<div class='metric-card'>"
                    f"<div class='metric-title'>Status vs Climatology</div>"
                    f"<div class='metric-value'>{status_color}</div>"
                    f"</div>",
                    unsafe_style_html=True
                )
            with c_val3:
                st.markdown(
                    f"<div class='metric-card'>"
                    f"<div class='metric-title'>Climatological P95</div>"
                    f"<div class='metric-value'>{val_results['climatological_p95_threshold']} mm</div>"
                    f"</div>",
                    unsafe_style_html=True
                )
                
        # Generate dynamic plot
        fig, ax = plt.subplots(figsize=(6, 3))
        days = ["Day -2", "Day -1", "Event Day", "Day +1", "Day +2"]
        # Generate curve mimicking hydrograph peaks
        simulated_hydrograph = [25.0, 48.0, 185.0, 110.0, 35.0] if active_event["hazard_category"] == "Tropical Cyclone" else [10.0, 15.0, 120.0, 65.0, 18.0]
        
        ax.plot(days, simulated_hydrograph, marker='o', color='#00bcd4', linewidth=2.5)
        ax.axhline(y=50.0, color='r', linestyle='--', label='Validation Threshold (P95)')
        ax.fill_between(days, simulated_hydrograph, alpha=0.1, color='#00bcd4')
        ax.set_ylabel("Intensity Value (mm or equivalent)")
        ax.set_title("Observational Hydrograph Validation Curve")
        ax.legend()
        st.pyplot(fig)
        
st.markdown("---")
st.markdown("Developed by the AI-RS-GIS-LABS team. Underpinned by Google LangExtract character grounding architectures.")
