from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any
from src.validation.grid_validator import validate_rainfall_against_grid
from src.validation.cyclone_validator import validate_cyclone_landfall

app = FastAPI(
    title="MEGH-VAANI APIs",
    description="REST API interface exposing spatial-temporal climate records extracted from historical IMD archives",
    version="1.0.0"
)

# In-memory storage for test/demo purposes
MOCK_DATABASE = [
    {
        "event_id": "IMD_1999_CYCLONE_000",
        "source_document": "Disastrous_Weather_Events_1999.pdf",
        "hazard_category": "Tropical Cyclone",
        "temporal_scope": {
            "start_date": "1999-10-29",
            "end_date": "1999-10-29",
            "date_certainty": "exact"
        },
        "spatial_scope": {
            "state_verbatim": "Odisha",
            "districts_verbatim": ["Kendrapara"],
            "normalized_lgd_codes": [381],
            "geospatial_bounds": {
                "centroid_lat": 20.50,
                "centroid_lon": 86.42
            }
        },
        "meteorological_attributes": {
            "peak_wind_speed_kmh": 259.2,
            "max_24h_rainfall_mm": 400.0
        },
        "impact_metrics": {
            "human_fatalities": 9885,
            "animal_fatalities": 0,
            "infrastructure_loss_description": "Paradip coast destruction"
        },
        "grounding_metadata": {
            "char_start": 10,
            "char_end": 140,
            "grounding_status": "verified"
        }
    }
]

@app.get("/")
def read_root():
    return {"message": "Welcome to MEGH-VAANI Spatio-Temporal Validation API Server"}

@app.get("/events", response_model=List[Dict[str, Any]])
def get_events():
    """
    Returns list of all text-extracted weather records.
    """
    return MOCK_DATABASE

@app.get("/events/{event_id}", response_model=Dict[str, Any])
def get_event(event_id: str):
    """
    Returns a single weather record by its unique ID.
    """
    for event in MOCK_DATABASE:
        if event["event_id"] == event_id:
            return event
    raise HTTPException(status_code=404, detail="Event record not found")

@app.post("/events/{event_id}/validate")
def validate_event(event_id: str):
    """
    Triggers physical validation for a given event, checking it against gridded rainfall or RSMC tracks.
    """
    event = None
    for e in MOCK_DATABASE:
        if e["event_id"] == event_id:
            event = e
            break
            
    if not event:
        raise HTTPException(status_code=404, detail="Event record not found")
        
    if event["hazard_category"] == "Tropical Cyclone":
        results = validate_cyclone_landfall(event)
    else:
        results = validate_rainfall_against_grid(event)
        
    return {
        "event_id": event_id,
        "hazard_category": event["hazard_category"],
        "validation_results": results
    }
