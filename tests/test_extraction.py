import pytest
from unittest.mock import MagicMock, patch
from src.extraction.schemas import MeteorologicalEventSchema
from src.extraction.extract_engine import IMDExtractionEngine

# Mocking the langextract library since it might not be fully installed/authenticated in tests
@patch("langextract.extract")
def test_extraction_engine_grounding(mock_extract):
    """
    Tests that IMDExtractionEngine correctly processes raw text and validates character grounding.
    """
    # Configure mock return value from langextract
    mock_extraction_instance = MagicMock()
    mock_extraction_instance.dict.return_value = {
        "hazard_category": "Tropical Cyclone",
        "temporal_scope": {
            "start_date": "1999-10-29",
            "end_date": "1999-10-29",
            "date_certainty": "exact"
        },
        "spatial_scope": {
            "state_verbatim": "Odisha",
            "districts_verbatim": ["Kendrapara"]
        },
        "meteorological_attributes": {
            "peak_wind_speed_kmh": 259.2,
            "max_24h_rainfall_mm": 400.0
        },
        "impact_metrics": {
            "human_fatalities": 9885,
            "infrastructure_loss_description": "Paradip coast destruction"
        }
    }
    
    # Simulate valid grounding
    mock_extraction_instance.char_interval = (10, 140)
    
    # Simulate ungrounded extraction (char_interval = None)
    mock_ungrounded_instance = MagicMock()
    mock_ungrounded_instance.dict.return_value = {
        "hazard_category": "Heavy Rainfall",
        "temporal_scope": {"start_date": "2000-01-01"},
        "spatial_scope": {"state_verbatim": "Unknown", "districts_verbatim": []}
    }
    mock_ungrounded_instance.char_interval = None
    
    mock_extract.return_value = [mock_extraction_instance, mock_ungrounded_instance]
    
    engine = IMDExtractionEngine("config/default_config.yaml")
    results = engine.run_extraction(
        document_text="A severe cyclonic storm hit Odisha...",
        source_filename="Disastrous_Weather_Events_1999.pdf"
    )
    
    # Grounding_strict is True by default, so the ungrounded event should be filtered out
    assert len(results) == 1
    assert results[0]["event_id"].startswith("IMD_1999_TROPICAL_CYCLONE_")
    assert results[0]["grounding_metadata"]["grounding_status"] == "verified"
    assert results[0]["grounding_metadata"]["char_start"] == 10
