import os
import logging
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, Any

logger = logging.getLogger(__name__)

# Mock Central Water Commission (CWC) gauge level records for testing
MOCK_GAUGE_RECORDS = [
    {
        "river": "Mahanadi",
        "station": "Kendrapara",
        "timestamp": "1999-10-29 12:00:00",
        "gauge_height_m": 12.50,
        "danger_level_m": 10.00
    },
    {
        "river": "Ganga",
        "station": "Kanpur",
        "timestamp": "2008-08-20 08:00:00",
        "gauge_height_m": 108.20,
        "danger_level_m": 103.00
    }
]

def validate_flood_gauge(
    extracted_event: Dict[str, Any],
    cwc_gauge_csv: str = "data/external/cwc_gauge_levels.csv",
    tolerance_hours: int = 24
) -> Dict[str, Any]:
    """
    Validates a river flooding event against Central Water Commission (CWC)
    gauge measurements. Confirms if water level exceeded danger level
    within ±24 hours of reported event dates.
    """
    start_date_str = extracted_event["temporal_scope"]["start_date"]
    districts = extracted_event["spatial_scope"].get("districts_verbatim", [])
    
    logger.info(f"Validating river flood gauge for event {extracted_event['event_id']}")
    
    # Parse event start timestamp
    try:
        event_time = datetime.strptime(start_date_str, "%Y-%m-%d")
    except ValueError:
        event_time = datetime.now()
        
    # 1. Load actual CWC gauge data if available, otherwise use mock
    gauge_records = []
    has_real_records = False
    
    if os.path.exists(cwc_gauge_csv):
        try:
            df = pd.read_csv(cwc_gauge_csv)
            gauge_records = df.to_dict("records")
            has_real_records = True
        except Exception as e:
            logger.error(f"Error loading CWC gauge database: {e}. Using mockup.")
            
    if not gauge_records:
        gauge_records = MOCK_GAUGE_RECORDS
        
    # Validation scan: search within district names and temporal window
    matched_record = None
    max_breach = -999.0
    
    for record in gauge_records:
        # Check spatial mapping: station or river intersects districts verbatim
        spatial_match = any(
            dist.lower() in record["station"].lower() or dist.lower() in record["river"].lower()
            for dist in districts
        )
        
        if spatial_match:
            record_time = datetime.strptime(record["timestamp"], "%Y-%m-%d %H:%M:%S")
            time_diff = abs(record_time - event_time)
            
            # Check temporal window (±24 hours)
            if time_diff <= timedelta(hours=tolerance_hours):
                breach = record["gauge_height_m"] - record["danger_level_m"]
                if breach > max_breach:
                    max_breach = breach
                    matched_record = record

    if matched_record is not None:
        is_validated = max_breach >= 0.0
        observed_height = matched_record["gauge_height_m"]
        danger_level = matched_record["danger_level_m"]
        
        # Scaling confidence based on breach amount (higher breach = higher confidence)
        confidence = 1.0 if is_validated else max(0.0, 1.0 - abs(max_breach) / 2.0)
    else:
        # If no station matched within the temporal-spatial threshold
        is_validated = False
        observed_height = 0.0
        danger_level = 0.0
        max_breach = 0.0
        confidence = 0.0
        logger.warning(f"No CWC gauge records matched within spatio-temporal thresholds for event date: {start_date_str}")
        
    return {
        "event_id": extracted_event["event_id"],
        "is_validated": is_validated,
        "river_stage_danger_level_breach_meters": round(max_breach, 2),
        "observed_peak_gauge_height_m": observed_height,
        "danger_level_m": danger_level,
        "validation_confidence": round(confidence, 2),
        "validation_method": "CWC_River_Gauge_Danger_Level",
        "gauge_source": "cwc_stations" if has_real_records else "mock_database"
    }
