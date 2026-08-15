import pytest
from src.validation.grid_validator import validate_rainfall_against_grid
from src.validation.cyclone_validator import validate_cyclone_landfall, haversine_distance
from src.validation.gauge_validator import validate_flood_gauge

def test_haversine_distance():
    """
    Verifies that the Haversine distance calculator works correctly.
    """
    # Distance between Paradip (20.31, 86.61) and Kendrapara centroid (20.50, 86.42)
    # Approx 28.5 km
    dist = haversine_distance(20.31, 86.61, 20.50, 86.42)
    assert 25.0 < dist < 32.0

def test_cyclone_validation_algorithm():
    """
    Tests spatial matching of cyclone landfall coordinates against RSMC Best Tracks.
    """
    event = {
        "event_id": "IMD_1999_CYCLONE_000",
        "hazard_category": "Tropical Cyclone",
        "temporal_scope": {"start_date": "1999-10-29"},
        "spatial_scope": {
            "geospatial_bounds": {
                "centroid_lat": 20.50,  # Kendrapara (close to Paradip best track at 20.31)
                "centroid_lon": 86.42
            }
        }
    }
    
    res = validate_cyclone_landfall(event, max_displacement_km=50.0)
    assert res["is_validated"] is True
    assert res["haversine_displacement_km"] < 50.0
    assert res["matched_track_name"] == "ORISSA_SUPER_CYCLONE"

def test_rainfall_percentile_validation():
    """
    Tests the area-average daily rainfall percentile validation check.
    """
    event = {
        "event_id": "IMD_1998_RAIN_002",
        "hazard_category": "Heavy Rainfall",
        "temporal_scope": {"start_date": "1998-06-04", "end_date": "1998-06-06"},
        "spatial_scope": {
            "geospatial_bounds": {
                "centroid_lat": 22.47,
                "centroid_lon": 70.06
            }
        }
    }
    
    # Validation against mock grid should pass since base scale is set high
    res = validate_rainfall_against_grid(event, p95_climatology_fallback=100.0)
    assert res["is_validated"] is True
    assert res["observed_peak_rainfall_mm"] >= 100.0

def test_flood_gauge_validation():
    """
    Tests flood gauge water level validation against CWC danger limits.
    """
    event = {
        "event_id": "IMD_2008_FLOOD_005",
        "hazard_category": "Flood",
        "temporal_scope": {"start_date": "2008-08-20"},
        "spatial_scope": {
            "districts_verbatim": ["Kanpur"]
        }
    }
    
    res = validate_flood_gauge(event, tolerance_hours=24)
    # Mock data matches Ganga at Kanpur on 2008-08-20 with peak level of 108.2m > 103.0m danger level
    assert res["is_validated"] is True
    assert res["river_stage_danger_level_breach_meters"] == 5.20
    assert res["validation_confidence"] == 1.0
