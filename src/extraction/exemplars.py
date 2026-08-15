import langextract as lx

def get_extraction_exemplars():
    """
    Returns a list of lx.data.ExampleData exemplars for few-shot prompt alignment in langextract.
    Ensures that exemplars utilize verbatim text segments to align grounding anchors.
    """
    return [
        lx.data.ExampleData(
            text=(
                "A severe cyclonic storm crossed the Odisha coast near Paradip on 29th October 1999. "
                "It generated maximum sustained winds of 140 knots and caused heavy rainfall exceeding 400 mm in Kendrapara, "
                "resulting in 9,885 human fatalities. Landfall occurred at 10:30 UTC."
            ),
            extractions=[
                lx.data.Extraction(
                    extraction_class="MeteorologicalEventSchema",
                    extraction_text="severe cyclonic storm crossed the Odisha coast near Paradip on 29th October 1999",
                    attributes={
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
                            "peak_wind_speed_kmh": 259.2,  # 140 knots * 1.852
                            "max_24h_rainfall_mm": 400.0
                        },
                        "impact_metrics": {
                            "human_fatalities": 9885,
                            "infrastructure_loss_description": "crossed the Odisha coast near Paradip"
                        }
                    }
                )
            ]
        ),
        lx.data.ExampleData(
            text=(
                "During 4-10 June 1998, a very severe cyclonic storm hammered coastal Gujarat. "
                "Extensive damage was recorded in Kandla port infrastructure and coastal telecommunication towers. "
                "Verbatim reports state the storm hit Kachchh, Jamnagar, and Rajkot. The minimum central pressure fell to 958 hPa, "
                "accompanied by a maximum wind speed of 165 km/h. Local authorities reported 1,173 human deaths "
                "and 10,618 livestock fatalities."
            ),
            extractions=[
                lx.data.Extraction(
                    extraction_class="MeteorologicalEventSchema",
                    extraction_text="very severe cyclonic storm hammered coastal Gujarat",
                    attributes={
                        "hazard_category": "Tropical Cyclone",
                        "temporal_scope": {
                            "start_date": "1998-06-04",
                            "end_date": "1998-06-10",
                            "date_certainty": "exact"
                        },
                        "spatial_scope": {
                            "state_verbatim": "Gujarat",
                            "districts_verbatim": ["Kachchh", "Jamnagar", "Rajkot"]
                        },
                        "meteorological_attributes": {
                            "peak_wind_speed_kmh": 165.0,
                            "minimum_pressure_hpa": 958.0
                        },
                        "impact_metrics": {
                            "human_fatalities": 1173,
                            "animal_fatalities": 10618,
                            "infrastructure_loss_description": "Extensive damage was recorded in Kandla port infrastructure and coastal telecommunication towers."
                        }
                    }
                )
            ]
        )
    ]
