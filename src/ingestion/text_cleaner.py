import re

def clean_ocr_artifacts(text: str) -> str:
    """
    Cleans common legacy OCR artifacts, line break errors, and multi-space issues.
    """
    # Replace common OCR misreadings of bullet points or dividers
    cleaned = re.sub(r'^[•▪\-*o]\s*', '* ', text, flags=re.MULTILINE)
    
    # Fix words split by hyphens at end of line (e.g. cycl- \none -> cyclone)
    cleaned = re.sub(r'(\w+)-\s*\n\s*(\w+)', r'\1\2', cleaned)
    
    # Standardize multiple consecutive empty lines to a single empty line
    cleaned = re.sub(r'\n\s*\n+', '\n\n', cleaned)
    
    # Standardize multiple spaces and tab characters
    cleaned = re.sub(r'[ \t]+', ' ', cleaned)
    
    # Rectify common IMD-specific text OCR noise (e.g. "o C" for "°C" or "C." for "°C")
    cleaned = re.sub(r'(\d+)\s*(?:o\s*C|C\b|\xbaC)', r'\1°C', cleaned)
    
    return cleaned.strip()

def text_cleaner_pipeline(text: str) -> str:
    """
    Ingestion text processing pipeline.
    """
    return clean_ocr_artifacts(text)
