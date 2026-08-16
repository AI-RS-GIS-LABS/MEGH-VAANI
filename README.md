# MEGH-VAANI: Grounded LLM Information Extraction and Hydro-Meteorological Validation Pipeline

[![Python Version](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-Apache%202.0-orange.svg)](LICENSE)
[![Framework](https://img.shields.io/badge/framework-Google%20LangExtract-green.svg)](https://github.com/google/langextract)

**MEGH-VAANI** (*Voice of the Clouds*) is an advanced scientific extraction and validation pipeline designed to digitize, index, and verify over a century of unstructured historical weather records from the **India Meteorological Department (IMD)**.

By leveraging Google's **LangExtract** framework for character-level LLM grounding and Gemini architectures, the system transforms historical printed summaries, scanned reports, and cyclone tracks (1895–2025) into a relational geospatial database. To prevent hallucinations and establish absolute provenance, every extracted record is physically cross-validated against daily high-resolution gridded rain observations ($0.25^\circ \times 0.25^\circ$), cyclone track databases, and river gauge readings.

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[Unstructured IMD Archives: PDFs, Scans, Monographs] --> B[Phase 1: Ingestion & OCR]
    B --> C[Markdown Transformed Text Chunks]
    C --> D[Phase 2: LangExtract Engine]
    D --> |Verbatim Prompting + ExampleData| E{Character Grounding Verify}
    E -->|char_interval = None| F[Discarded Hallucination]
    E -->|Grounded| G[Phase 3: Geospatial Normalization]
    G -->|LGD Gazetteer + Centroid Mapping| H[PostGIS Relational Database]
    H --> I[Phase 4: Hydro-Meteorological Validation]
    J[IMD 0.25° Gridded Rainfall / RSMC Tracks] --> I
    I --> K[Validated Climatic Database & Streamlit Dashboard]
```

---

## 🛠️ Pipeline Phase Execution & Mechanics

### Phase 1: Ingestion and Pre-Processing
Legacy printed monographs (1895–2012) undergo PDF layout analysis and text clean-up to remove OCR line-break errors, hyphen split words, and encoding noise. Vector PDFs are parsed directly into structured Markdown text.

### Phase 2: Grounded LLM Extraction
Powered by Google's `langextract`, we instantiate schema definitions using `Pydantic` models. The library splits large text blocks into overlapping chunks (configured by `max_char_buffer`) and performs multi-pass extraction.
To ensure absolute provenance, the pipeline checks:
$$\text{Valid Extractions} = \{e \in E \mid e.\text{char\_interval} \neq \text{None}\}$$

#### Few-Shot Prompt Alignment Configuration
Exemplars are configured chronologically with verbatim context using the `ExampleData` schema:
```python
import langextract as lx
from src.extraction.schemas import MeteorologicalEventSchema

examples = [
    lx.data.ExampleData(
        text="A severe cyclonic storm crossed the Odisha coast near Paradip on 29th October 1999...",
        extractions=[
            lx.data.Extraction(
                extraction_class="MeteorologicalEventSchema",
                extraction_text="severe cyclonic storm crossed the Odisha coast near Paradip on 29th October 1999",
                attributes={
                    "hazard_category": "Tropical Cyclone",
                    "temporal_scope": {"start_date": "1999-10-29", "date_certainty": "exact"}
                }
            )
        ]
    )
]
```

### Phase 3: Geospatial & Temporal Normalization
*   **Temporal Normalization:** Dates are parsed and standardized into ISO-8601 (`YYYY-MM-DD`).
*   **Geospatial Resolution:** Verbatim historical toponyms (e.g., "Cawnpore", "Poona") are normalized to modern standard equivalents ("Kanpur", "Pune").
*   **Centroid Calculation:** District polygons $S$ are mapped to Local Government Directory (LGD) codes, and their spatial centroids $(\bar{\lambda}, \bar{\phi})$ are derived:
$$\bar{\lambda} = \frac{1}{A} \iint_{S} x \, dA, \quad \bar{\phi} = \frac{1}{A} \iint_{S} y \, dA$$

### Phase 4: Hydro-Meteorological Validation
Each text-extracted record is validated against high-resolution physical grids:
1.  **Precipitation Check (Pai et al., 2014):**
    For an extracted event in district $S_d$ during time interval $T = [t_{\text{start}}, t_{\text{end}}]$, the daily area-averaged rainfall $R_a(S_d, t)$ is computed:
$$R_a(S_d, t) = \frac{1}{|N_g|} \sum_{g \in S_d} R(g, t)$$
    Where $N_g$ is the number of $0.25^\circ$ grid cells intersecting the district. The event is validated if rainfall exceeds the climatological 95th percentile ($P_{95}$) for that calendar month:
$$\text{Validation Check} = \begin{cases} 1 & \text{if } \max_{t \in T} R_a(S_d, t) \ge P_{95}(S_d, \text{month}) \\ 0 & \text{otherwise} \end{cases}$$

2.  **Cyclone Landfall Displacement Metric:**
    Landfall coordinates ($L_{\text{text}}$) are matched against official RSMC 6-hourly best-track coordinates ($L_{\text{track}}$) using the Haversine displacement metric:
$$\Delta d = 2 r \arcsin\left(\sqrt{\sin^2\left(\frac{\phi_2-\phi_1}{2}\right) + \cos(\phi_1)\cos(\phi_2)\sin^2\left(\frac{\lambda_2-\lambda_1}{2}\right)}\right)$$
    *Displacements where $\Delta d \le 50\text{ km}$ confirm high extraction fidelity.*

---

## 📂 Repository Structure

```
├── config/
│   ├── default_config.yaml   # Extraction variables and validation thresholds
│   └── database.sql          # PostGIS spatio-temporal validation database schema
├── data/
│   ├── raw/                  # Placeholder for raw IMD PDFs and reports
│   ├── processed/            # Intermediary clean markdown files
│   ├── external/             # IMD daily gridded NetCDFs, RSMC tracks, LGD shapefiles
│   └── gazetteer/            # Historical place names crosswalk mapping
├── src/
│   ├── ingestion/            # Phase 1: OCR formatting and cleaning pipeline
│   ├── extraction/           # Phase 2: Grounded langextract pipeline
│   ├── normalization/        # Phase 3: LGD code lookup and coordinate resolution
│   ├── validation/           # Phase 4: Hydro-meteorological verification checking
│   ├── analysis/             # Second-order reporting bias & cascade estimators
│   ├── api/                  # RESTful API backend exposing validated events
│   └── dashboard/            # Streamlit interactive visualization UI
├── tests/                    # Unit and integration test suites
├── requirements.txt          # Python dependency package manifests
└── pyproject.toml            # Poetry/Setuptools metadata packaging manifest
```


---

## 📥 Data Download Guide

Before running the pipeline, you need to download the external physical observational datasets (gridded rainfall maps, storm tracks, etc.). We provide an automated utility script under `src/utils/download_data.py` to fetch open-access datasets.

### 1. Run the Automated Download Script
This script downloads the NOAA IBTrACS cyclone track dataset for the North Indian Ocean and utilizes the `imdlib` library to retrieve IMD's 0.25° gridded daily rainfall series:

```bash
# Verify directories are created and download both cyclone tracks and default 1998-2024 grids
python src/utils/download_data.py --start-year 1998 --end-year 2024
```

Command options:
*   `--start-year` / `--end-year`: Specify temporal range for IMD gridded daily rainfall datasets.
*   `--skip-rain`: Skip downloading gridded rainfall data.
*   `--skip-cyclones`: Skip downloading cyclone track CSVs.

### 2. Manual / Supplementary Data Sources
*   **IMD Gridded Daily Rainfall (Pai et al., 2014):** If the automated utility runs into rate-limiting, you can download files directly from the [IMD Pune Gridded Data Portal](https://cdsp.imdpune.gov.in/home_gridded_data.php) and place the year-wise `.grd` or converted `.nc` NetCDF files under `data/external/rain_grid/`.
*   **RSMC Cyclone Tracks:** The official tropical cyclone track records can be retrieved from the [RSMC New Delhi Portal](https://rsmcnewdelhi.imd.gov.in/). They are also compiled globally in the [NOAA IBTrACS database](https://www.ncei.noaa.gov/products/international-best-track-archive).
*   **CWC River Gauges:** Gauge heights and Danger Level heights are acquired from the [Central Water Commission (CWC) WRIS Portal](https://indiawris.gov.in/wris/). Save these tables to `data/external/cwc_gauge_levels.csv`.
*   **Historical District Shapefiles:** District boundary vectors with Local Government Directory (LGD) coding can be sourced from geographic repositories like [Spatial Data India](https://github.com/datameet/maps) and saved in `data/external/india_districts_historic.shp`.

---

## 🚀 Quick Start Guide


### 1. Installation
Clone the repository and install the library in editable mode:
```bash
pip install -r requirements.txt
pip install -e .
```

### 2. Database Setup (PostgreSQL + PostGIS)
Create the spatial database and execute the schema initialization script:
```bash
createdb megh_vaani_spatial
psql -d megh_vaani_spatial -f config/database.sql
```

### 3. Run Validation Tests
Verify the entire codebase logic including Haversine distance computations and gridded rainfall slicing thresholds:
```bash
pytest tests/
```

### 4. Start the Interactive Dashboard
Launch the Streamlit dashboard to audit extracted events side-by-side with spatial-temporal observational records:
```bash
streamlit run src/dashboard/app.py
```
*Note: In the absence of heavy physical datasets locally, the pipeline executes a simulated fallback mode, rendering fully functional hydrographs and offset calculations.*
