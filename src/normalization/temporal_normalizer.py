import re
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

MONTH_MAP = {
    "january": 1, "jan": 1,
    "february": 2, "feb": 2,
    "march": 3, "mar": 3,
    "april": 4, "apr": 4,
    "may": 5,
    "june": 6, "jun": 6,
    "july": 7, "jul": 7,
    "august": 8, "aug": 8,
    "september": 9, "sep": 9, "sept": 9,
    "october": 10, "oct": 10,
    "november": 11, "nov": 11,
    "december": 12, "dec": 12
}

def normalize_date(date_str: str, default_year: int = 2000) -> str:
    """
    Parses historical text date formats and returns ISO 8601 (YYYY-MM-DD).
    
    Handles:
      - "29th October 1999" -> "1999-10-29"
      - "4-10 June 1998" (given start date "4 June 1998") -> "1998-06-04"
      - "June 1998" -> "1998-06-01"
      - "1999-10-29" -> "1999-10-29"
    """
    if not date_str:
        return f"{default_year}-01-01"
        
    date_clean = date_str.lower().strip()
    
    # 1. Check if already ISO 8601
    if re.match(r'^\d{4}-\d{2}-\d{2}$', date_clean):
        return date_clean
        
    # Remove ordinal suffixes (st, nd, rd, th)
    date_clean = re.sub(r'(\d+)(st|nd|rd|th)', r'\1', date_clean)
    
    # Pattern: 29 October 1999
    match_full = re.search(r'(\d+)\s+([a-z]+)\s+(\d{4})', date_clean)
    if match_full:
        day = int(match_full.group(1))
        month_name = match_full.group(2)
        year = int(match_full.group(3))
        month = MONTH_MAP.get(month_name, 1)
        try:
            return datetime(year, month, day).strftime("%Y-%m-%d")
        except ValueError:
            pass

    # Pattern: October 1999 (default to first day of month)
    match_month_year = re.search(r'([a-z]+)\s+(\d{4})', date_clean)
    if match_month_year:
        month_name = match_month_year.group(1)
        year = int(match_month_year.group(2))
        month = MONTH_MAP.get(month_name, 1)
        return datetime(year, month, 1).strftime("%Y-%m-%d")

    # Pattern: 4-10 June 1998 (extract start day '4')
    match_range = re.search(r'(\d+)\s*-\s*(\d+)\s+([a-z]+)\s+(\d{4})', date_clean)
    if match_range:
        day = int(match_range.group(1))
        month_name = match_range.group(3)
        year = int(match_range.group(4))
        month = MONTH_MAP.get(month_name, 1)
        try:
            return datetime(year, month, day).strftime("%Y-%m-%d")
        except ValueError:
            pass

    # Standard fallback
    logger.warning(f"Could not parse fuzzy date: '{date_str}'. Falling back to default format.")
    return date_str
