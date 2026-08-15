import os
import math
import logging
import pandas as pd
from typing import Dict, Any

logger = logging.getLogger(__name__)

def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Computes the great-circle distance between two points on the sphere.
    """
    # Convert latitude and longitude to radians
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)
    
    # Haversine formula
    a = (math.sin(delta_phi / 2.0) ** 2 + 
         math.cos(phi1) * math.cos(phi2) * 
         math.sin(delta_lambda / 2.0) ** 2)
    c = 2.0 * math.asin(math.sqrt(a))
    r = 6371.0  # Radius of Earth in kilometers
    return r * c

# Mock Best Track Records for testing
MOCK_CYCLONE_TRACKS = [
    {
        "date": "1999-10-29",
        "name": "ORISSA_SUPER_CYCLONE",
        "lat": 20.31,
        "lon": 86.61,  # Near Paradip
        "msw_knots": 140.0,
        "mcp_hpa": 912.0
    },
    {
        "date": "1998-06-09",
        "name": "KANDLA_CYCLONE",
        "lat": 22.80,
        "lon": 70.10,  # Near Kandla Port
        "msw_knots": 90.0,
        "mcp_hpa": 958.0
    }
]

def validate_cyclone_landfall(
    extracted_event: Dict[str, Any],
    best_track_csv: str = "data/external/rsmc_best_tracks.csv",
    max_displacement_km: float = 50.0
) -> Dict[str, Any]:
    """
    Validates the landfall location of an extracted tropical cyclone against
    the RSMC New Delhi Cyclone Best Track Database using the Haversine metric.
    """
    start_date = extracted_event["temporal_scope"]["start_date"]
    centroid = extracted_event["spatial_scope"].get("geospatial_bounds", {})
    text_lat = centroid.get("centroid_lat", 20.0)
    text_lon = centroid.get("centroid_lon", 78.0)
    
    logger.info(f"Validating cyclone track for {extracted_event['event_id']} on {start_date}")
    
    # 1. Load actual best-track data if available, otherwise use mock
    best_track_records = []
    has_real_tracks = False
    
    if os.path.exists(best_track_csv):
        try:
            df = pd.read_csv(best_track_csv)
            best_track_records = df.to_dict("records")
            has_real_tracks = True
        except Exception as e:
            logger.error(f"Error loading RSMC Best Tracks: {e}. Using mockup.")
            
    if not best_track_records:
        best_track_records = MOCK_CYCLONE_TRACKS
        
    # Match record by temporal proximity (same day/month/year)
    matched_record = None
    min_dist = float("inf")
    
    for record in best_track_records:
        if record["date"] == start_date:
            dist = haversine_distance(text_lat, text_lon, record["lat"], record["lon"])
            if dist < min_dist:
                min_dist = dist
                matched_record = record
                
    # If no exact match on date, match by month-year proximity
    if matched_record is None:
        for record in best_track_records:
            if record["date"][:7] == start_date[:7]:
                dist = haversine_distance(text_lat, text_lon, record["lat"], record["lon"])
                if dist < min_dist:
                    min_dist = dist
                    matched_record = record

    if matched_record is not None:
        displacement = min_dist
        is_validated = displacement <= max_displacement_km
        # Confidence score decreases as displacement distance increases up to 100km
        confidence = max(0.0, 1.0 - (displacement / 100.0))
        track_name = matched_record["name"]
    else:
        # Fallback if no matching track record found
        logger.warning(f"No cyclone track record matched for date: {start_date}")
        displacement = 999.0
        is_validated = False
        confidence = 0.0
        track_name = "UNMATCHED"
        
    return {
        "event_id": extracted_event["event_id"],
        "is_validated": is_validated,
        "haversine_displacement_km": round(displacement, 2),
        "matched_track_name": track_name,
        "validation_confidence": round(confidence, 2),
        "validation_method": "RSMC_Cyclone_Best_Track",
        "track_source": "rsmc_best_tracks" if has_real_tracks else "mock_database"
    }
