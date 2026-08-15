import pytest
from src.normalization.spatial_resolver import SpatialResolver
from src.normalization.temporal_normalizer import normalize_date

def test_historical_toponym_normalization():
    """
    Tests that historical toponyms are correctly mapped to modern district/state equivalents.
    """
    resolver = SpatialResolver()
    
    # Test gazetteer dictionary mapping
    assert resolver.normalize_district_name("Cawnpore") == "Kanpur"
    assert resolver.normalize_district_name("Poona") == "Pune"
    assert resolver.normalize_district_name("Orissa") == "Odisha"
    
    # Test centroid and LGD retrieval
    lgd_code, lat, lon = resolver.get_district_details("Kendrapara")
    assert lgd_code == 381
    assert lat == 20.50
    assert lon == 86.42

def test_date_parsing_formats():
    """
    Tests parsing of fuzzy/historical date structures in IMD reports.
    """
    # Verbatim exact date
    assert normalize_date("29th October 1999") == "1999-10-29"
    # Month-year only defaults to first day of month
    assert normalize_date("June 1998") == "1998-06-01"
    # Range format (extract start date)
    assert normalize_date("4-10 June 1998") == "1998-06-04"
    # Already normalized ISO 8601
    assert normalize_date("2008-08-20") == "2008-08-20"
