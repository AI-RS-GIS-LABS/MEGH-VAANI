import logging
import yaml
import langextract as lx
from typing import List, Dict, Any
from .schemas import MeteorologicalEventSchema
from .exemplars import get_extraction_exemplars

logger = logging.getLogger(__name__)

class IMDExtractionEngine:
    """
    Core Extraction Engine leveraging Google's langextract to transform unstructured
    IMD text to structured, character-grounded event records.
    """
    def __init__(self, config_path: str = "config/default_config.yaml"):
        with open(config_path, "r") as f:
            self.config = yaml.safe_load(f)
            
        self.extraction_config = self.config.get("extraction", {})
        self.model_name = self.extraction_config.get("default_model", "gemini-2.5-flash")
        self.extraction_passes = self.extraction_config.get("extraction_passes", 2)
        self.max_char_buffer = self.extraction_config.get("max_char_buffer", 2000)
        self.grounding_strict = self.extraction_config.get("grounding_strict", True)
        
        # Load exemplars for few-shot alignment
        self.exemplars = get_extraction_exemplars()

    def run_extraction(self, document_text: str, source_filename: str) -> List[Dict[str, Any]]:
        """
        Executes the langextract pipeline. Returns a list of structured events
        that pass character-level grounding verification.
        """
        logger.info(f"Starting langextract pipeline on {source_filename} using {self.model_name}")
        
        prompt_instruction = (
            "Extract severe weather events, geographic locations (state, districts), "
            "temporal duration (start/end dates), meteorological parameters (wind, pressure, rain, temperature), "
            "and socioeconomic impact metrics (human/animal deaths, damage description). "
            "Ensure all attributes are extracted verbatim without paraphrasing."
        )
        
        # Call the langextract pipeline
        extractions = lx.extract(
            text=document_text,
            schema=MeteorologicalEventSchema,
            prompt=prompt_instruction,
            examples=self.exemplars,
            model=self.model_name,
            passes=self.extraction_passes,
            max_char_buffer=self.max_char_buffer
        )
        
        validated_events = []
        for idx, ext in enumerate(extractions):
            # Check for character-level grounding
            # If an extraction cannot be mapped back to character positions, it is considered ungrounded
            char_interval = getattr(ext, "char_interval", None)
            
            if char_interval is None:
                logger.warning(f"Rejecting ungrounded extraction (index {idx}): {ext}")
                if self.grounding_strict:
                    continue
            
            event_data = ext.dict()
            
            # Append grounding metadata
            event_data["grounding_metadata"] = {
                "char_start": char_interval[0] if char_interval else 0,
                "char_end": char_interval[1] if char_interval else 0,
                "grounding_status": "verified" if char_interval else "unverified"
            }
            
            # Construct a unique event ID if not present
            year = event_data.get("temporal_scope", {}).get("start_date", "YYYY-MM-DD")[:4]
            hazard = event_data.get("hazard_category", "WEATHER").upper().replace(" ", "_")
            event_data["event_id"] = f"IMD_{year}_{hazard}_{idx:03d}"
            event_data["source_document"] = source_filename
            
            validated_events.append(event_data)
            
        logger.info(f"Extraction completed. Retained {len(validated_events)} out of {len(extractions)} extractions.")
        return validated_events
