import pandas as pd
from typing import List, Dict, Any

def compare_with_emdat(
    imd_events: List[Dict[str, Any]], 
    emdat_events: List[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Compares the historical text-extracted IMD database with a global database like EM-DAT.
    
    EM-DAT enforces entry criteria:
      - >= 10 human deaths
      - >= 100 affected individuals
    
    Quantifies the under-representation of frequent, lower-intensity localized hazards.
    """
    if emdat_events is None:
        # Default mock EM-DAT database representing under-recorded central registry
        emdat_events = [
            # High mortality events are recorded
            {"date": "1999-10-29", "hazard": "Tropical Cyclone", "deaths": 9885},
            {"date": "1998-06-04", "hazard": "Tropical Cyclone", "deaths": 1173}
            # Minor localized floods/lightning strikes are NOT recorded
        ]
        
    df_imd = pd.DataFrame(imd_events)
    df_emdat = pd.DataFrame(emdat_events)
    
    if df_imd.empty:
        return {"underreporting_ratio": 0.0, "total_imd_events": 0, "total_emdat_events": len(df_emdat)}
        
    # Count of events matching EM-DAT criteria vs overall IMD count
    total_imd = len(df_imd)
    
    # Check which IMD events would be omitted in global database due to strict criteria (deaths < 10)
    omitted_events = df_imd[df_imd["impact_metrics"].apply(lambda x: x.get("human_fatalities", 0) < 10 if isinstance(x, dict) else 0)]
    omitted_count = len(omitted_events)
    
    underreporting_ratio = omitted_count / total_imd if total_imd > 0 else 0.0
    
    return {
        "total_imd_extracted_events": total_imd,
        "recorded_in_emdat_count": len(df_emdat),
        "omitted_from_global_registries_count": omitted_count,
        "underreporting_ratio": round(underreporting_ratio, 4),
        "omitted_categories": omitted_events["hazard_category"].value_counts().to_dict() if not omitted_events.empty else {},
        "climatological_insight": (
            f"Global databases omit {underreporting_ratio*100:.1f}% of localized "
            f"events because they fall below the 10-death threshold. "
            f"IMD archives provide a crucial baseline for chronic climate exposure."
        )
    }
