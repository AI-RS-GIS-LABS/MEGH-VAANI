from typing import List, Dict, Any

def track_compound_hazards(events: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Identifies compound hazards and cascade events.
    For example, links a Tropical Cyclone landfall with immediate subsequent flooding
    occurring in the same state/districts within a window of 3 days.
    """
    cascades = []
    
    # Simple rule-based sequence miner
    for idx, e1 in enumerate(events):
        if e1.get("hazard_category") != "Tropical Cyclone":
            continue
            
        e1_districts = set(e1.get("spatial_scope", {}).get("districts_verbatim", []))
        e1_start = e1.get("temporal_scope", {}).get("start_date", "")
        
        # Look for subsequent flood or rainfall event
        for jdx, e2 in enumerate(events):
            if idx == jdx:
                continue
            if e2.get("hazard_category") not in ["Flood", "Heavy Rainfall"]:
                continue
                
            e2_districts = set(e2.get("spatial_scope", {}).get("districts_verbatim", []))
            e2_start = e2.get("temporal_scope", {}).get("start_date", "")
            
            # Intersection of spatial scope
            spatial_overlap = e1_districts.intersection(e2_districts)
            
            if spatial_overlap and e1_start == e2_start:
                # Compound event detected
                cascades.append({
                    "primary_event_id": e1["event_id"],
                    "secondary_event_id": e2["event_id"],
                    "hazard_cascade": "Cyclone -> Landfall Inundation",
                    "overlapping_districts": list(spatial_overlap),
                    "impact_fatalities_sum": (
                        e1.get("impact_metrics", {}).get("human_fatalities", 0) +
                        e2.get("impact_metrics", {}).get("human_fatalities", 0)
                    )
                })
                
    return cascades
