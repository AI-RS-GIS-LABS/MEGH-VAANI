from pydantic import BaseModel, Field
from typing import List, Optional

class TemporalScope(BaseModel):
    start_date: str = Field(description="ISO-8601 formatted start date (YYYY-MM-DD) of the weather event.")
    end_date: Optional[str] = Field(None, description="ISO-8601 formatted end date (YYYY-MM-DD) if applicable.")
    date_certainty: str = Field("exact", description="Certainty level of the date extraction: 'exact', 'approximate', or 'fuzzy'.")

class SpatialScope(BaseModel):
    state_verbatim: str = Field(description="Name of the state where the event occurred as written in the text.")
    districts_verbatim: List[str] = Field(description="List of district names or regions affected as written in the text.")

class MeteorologicalAttributes(BaseModel):
    peak_wind_speed_kmh: Optional[float] = Field(None, description="Maximum sustained wind speed reported during the event in km/h.")
    minimum_pressure_hpa: Optional[float] = Field(None, description="Minimum central pressure estimated in hPa.")
    max_24h_rainfall_mm: Optional[float] = Field(None, description="Maximum recorded 24-hour rainfall in mm.")
    temperature_anomaly_celsius: Optional[float] = Field(None, description="Temperature anomaly departure from normal in degrees Celsius.")

class ImpactMetrics(BaseModel):
    human_fatalities: int = Field(0, description="Total number of direct human deaths/fatalities.")
    animal_fatalities: int = Field(0, description="Total number of livestock or animal deaths.")
    infrastructure_loss_description: Optional[str] = Field(None, description="Qualitative narrative description of structural damages, crops lost, or port shutdowns.")

class MeteorologicalEventSchema(BaseModel):
    """
    Schema representing a single disaster or climatic event extracted from the historical IMD monographs.
    """
    hazard_category: str = Field(description="Category of the hazard: 'Tropical Cyclone', 'Heavy Rainfall', 'Heatwave', 'Coldwave', 'Flood', 'Thunderstorm'.")
    temporal_scope: TemporalScope
    spatial_scope: SpatialScope
    meteorological_attributes: Optional[MeteorologicalAttributes] = None
    impact_metrics: Optional[ImpactMetrics] = None
