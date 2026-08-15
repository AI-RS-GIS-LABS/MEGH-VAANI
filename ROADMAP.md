# Project Roadmap: MEGH-VAANI Development Strategy

This roadmap outlines the milestones for implementing, scaling, and operationalizing the extraction and validation framework across the complete India Meteorological Department (IMD) historical corpus (1895–2025).

```
   Phase 1           Phase 2           Phase 3           Phase 4           Phase 5
 [Ingestion]  ──►  [Extraction]  ──► [Geospatial]  ──► [Validation]  ──► [Downstream]
  (M1 - M3)         (M4 - M6)         (M7 - M9)        (M10 - M12)        (Y2 & Beyond)
```

---

## 📅 Milestones & Deliverables

### Phase 1: Archive Ingestion & Layout Segmentation (Months 1 – 3)
*   **Monograph OCR Pipelines:** Implement Tesseract/EasyOCR fallback scripts with custom layout-aware preprocessing engines (DeepDoc) for typed archives (1895–2012).
*   **Markdown Standardization:** Develop structural parser utilities converting PDF page elements into clean Markdown headers, lists, and tabular lines.
*   **Historical Gazetteers:** Populate initial mappings for British-era district names and spellings to standardize place descriptions before LGD resolution.

### Phase 2: Grounded LLM Extraction Setup (Months 4 – 6)
*   **Gemini 2.5 Flash & Pro Integration:** Build connectors with rate-limiting, error fallbacks, and multi-pass parallel processing chunk setups.
*   **Exemplar Libraries:** Create detailed, class-specific few-shot example matrices for the five IMD sub-categories:
    *   *All-Time Extremes & Annual summaries*
    *   *RSMC Cyclone & Depressions reports*
    *   *River Flood bulletins*
    *   *Seasonal Monsoon monographs*
*   **Verification Tuning:** Benchmarking extraction precision to confirm that ungrounded extractions (`char_interval = None`) are cleanly rejected.

### Phase 3: Spatial-Temporal Database Deployment (Months 7 – 9)
*   **PostGIS Infrastructure:** Setup Dockerized PostgreSQL database containers initialized with spatial indexing.
*   **Dynamic Boundary Tracking:** Implement boundary resolution maps to trace historical split and merged districts in India (e.g., Jharkhand bifurcation in 2000).
*   **Centroid Resolution API:** Script centroid calculation queries that compute district coordinates automatically when matched to modern LGD codes.

### Phase 4: Observational Grid Validation Engine (Months 10 – 12)
*   **IMD 0.25° Daily Rainfall Grid:** Automate downloads and indexing of Pai et al. (2014) gridded rainfall datasets in NetCDF formats.
*   **Cyclone Best-Track Matcher:** Incorporate Haversine displacement algorithms matching RSMC track datasets within a 50 km boundary.
*   **River Level Breaches:** Connect the pipeline to Central Water Commission (CWC) gauge level CSV files to evaluate Danger Level breach intervals.
*   **Confidence Scoring:** Formulate overall event confidence indexes ($S_{\text{val}}$) based on the combined physical observation checks.

### Phase 5: Downstream Research & Policy Applications (Year 2 & Beyond)
*   **Omission Bias Correction:** Quantify underreporting patterns of localized weather casualties (e.g., lightning strikes) compared against EM-DAT databases.
*   **Impact-Based Forecasting (IBF):** Use validated disaster databases to fit impact damage matrix curves:
$$\text{Impact Score} = f(\text{Hazard Severity}, \text{Vulnerability}, \text{Historical Loss Ratio})$$
*   **Parametric Insurance Calibration:** Offer high-resolution verified agricultural payouts maps to crop insurance actuaries.
*   **API and Visual Dashboard Deployment:** Host public REST APIs and detailed map visualization panels for climatologists and disaster response planners.
