import logging
import pandas as pd
import geopandas as gpd
from shapely.geometry import Point
from typing import List, Dict, Any, Tuple

logger = logging.getLogger(__name__)

# Standard historical toponym mapping cross-walk
HISTORICAL_GAZETTEER = {
    "cawnpore": "Kanpur",
    "poona": "Pune",
    "calcutta": "Kolkata",
    "madras": "Chennai",
    "bombay": "Mumbai",
    "orissa": "Odisha",
    "vizagapatam": "Visakhapatnam",
    "pondicherry": "Puducherry",
    "gauhati": "Guwahati",
    "trichinopoly": "Tiruchirappalli"
}

# Standard coordinates for fallback centroid resolution (district center points)
DISTRICT_CENTROIDS = {
    "kendrapara": (20.50, 86.42, 381),    # (lat, lon, LGD code)
    "kachchh": (23.50, 69.80, 472),
    "jamnagar": (22.30, 70.05, 477),
    "rajkot": (22.25, 70.80, 479),
    "porbandar": (21.75, 69.80, 480),
    "kanpur": (26.46, 80.33, 290),
    "pune": (18.52, 73.85, 521),
    "paradip": (20.31, 86.61, 380) # Jagatsinghpur LGD 380
}

class SpatialResolver:
    """
    Geospatial entity resolution engine to map verbatim district names to
    standardized Local Government Directory (LGD) codes and centroids.
    """
    def __init__(self, gazetteer_path: str = None, shapefile_path: str = None):
        self.gazetteer = HISTORICAL_GAZETTEER.copy()
        if gazetteer_path:
            try:
                df = pd.read_csv(gazetteer_path)
                for _, row in df.iterrows():
                    self.gazetteer[str(row["historical"]).lower().strip()] = str(row["modern"]).strip()
            except Exception as e:
                logger.warning(f"Could not load custom gazetteer from {gazetteer_path}: {e}. Using defaults.")

        self.gdf = None
        if shapefile_path:
            try:
                self.gdf = gpd.read_file(shapefile_path)
                logger.info(f"Loaded historic district boundary shapefiles from {shapefile_path}")
            except Exception as e:
                logger.warning(f"Could not load shapefiles from {shapefile_path}: {e}. Fallback enabled.")

    def normalize_district_name(self, district_name: str) -> str:
        """
        Maps a potentially historical or misspelt district name to modern standard spelling.
        """
        clean_name = district_name.lower().strip()
        return self.gazetteer.get(clean_name, district_name)

    def get_district_details(self, district_name: str) -> Tuple[int, float, float]:
        """
        Resolves a district name to its LGD code and geographic centroid (Lat, Lon).
        """
        normalized_name = self.normalize_district_name(district_name)
        norm_key = normalized_name.lower().strip()
        
        # 1. Attempt shapefile lookup if shapefiles are available
        if self.gdf is not None:
            match = self.gdf[self.gdf["district"].str.lower() == norm_key]
            if not match.empty:
                lgd_code = int(match.iloc[0].get("lgd_code", 999))
                # Calculate centroid mathematically
                # λ = 1/A * ∬ x dA , ϕ = 1/A * ∬ y dA
                centroid = match.iloc[0].geometry.centroid
                return lgd_code, float(centroid.y), float(centroid.x)

        # 2. Static lookup fallback
        if norm_key in DISTRICT_CENTROIDS:
            lat, lon, lgd = DISTRICT_CENTROIDS[norm_key]
            return lgd, lat, lon

        # 3. Default fallback if not found
        logger.warning(f"Spatial boundary lookup failed for district: '{district_name}'. Assigning defaults.")
        return 999, 20.0, 78.0  # Centroid of India as generic fallback

    def resolve_event_spatial_scope(self, event_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Resolves the spatial scope of an extracted event.
        Adds normalized_lgd_codes and geospatial_bounds centroids to the event payload.
        """
        districts = event_data.get("spatial_scope", {}).get("districts_verbatim", [])
        
        lgd_codes = []
        lats = []
        lons = []
        
        for dist in districts:
            lgd_code, lat, lon = self.get_district_details(dist)
            lgd_codes.append(lgd_code)
            lats.append(lat)
            lons.append(lon)
            
        # Calculate mean centroid of all affected districts
        centroid_lat = sum(lats) / len(lats) if lats else 20.0
        centroid_lon = sum(lons) / len(lons) if lons else 78.0
        
        resolved_event = event_data.copy()
        resolved_event["spatial_scope"]["normalized_lgd_codes"] = lgd_codes
        resolved_event["spatial_scope"]["geospatial_bounds"] = {
            "centroid_lat": round(centroid_lat, 4),
            "centroid_lon": round(centroid_lon, 4)
        }
        
        return resolved_event
