-- MEGH-VAANI: Spatio-Temporal Spatially-Enabled Validation Database Schema
-- SQL target dialect: PostgreSQL + PostGIS extension

-- Enable PostGIS extension
CREATE EXTENSION IF NOT EXISTS postgis;

-- 1. Table for storing extracted climate/weather events from IMD text archives
CREATE TABLE IF NOT EXISTS event_extractions (
    event_id VARCHAR(100) PRIMARY KEY,
    source_document VARCHAR(255) NOT NULL,
    hazard_category VARCHAR(100) NOT NULL, -- e.g., 'Tropical Cyclone', 'Heavy Rainfall', 'Heatwave'
    start_date DATE NOT NULL,
    end_date DATE,
    date_certainty VARCHAR(50) DEFAULT 'exact', -- 'exact', 'approximate', 'fuzzy'
    state_verbatim VARCHAR(100),
    districts_verbatim TEXT[] NOT NULL,
    
    -- Extracted quantitative meteorological attributes
    peak_wind_speed_kmh NUMERIC(5, 2),
    minimum_pressure_hpa NUMERIC(6, 2),
    max_24h_rainfall_mm NUMERIC(6, 2),
    temperature_anomaly_celsius NUMERIC(4, 2),
    
    -- Extracted socioeconomic impact metrics
    human_fatalities INT DEFAULT 0,
    animal_fatalities INT DEFAULT 0,
    infrastructure_loss_description TEXT,
    
    -- Grounding metadata
    char_start INT NOT NULL,
    char_end INT NOT NULL,
    grounding_status VARCHAR(50) DEFAULT 'verified',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Reference Table: Local Government Directory (LGD) historical district mapping
CREATE TABLE IF NOT EXISTS lgd_districts (
    lgd_code INT PRIMARY KEY,
    district_name VARCHAR(100) NOT NULL,
    state_name VARCHAR(100) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    valid_from DATE,
    valid_to DATE,
    geom GEOMETRY(MultiPolygon, 4326) NOT NULL,
    centroid GEOMETRY(Point, 4326) NOT NULL
);

-- Create spatial index for geometries
CREATE INDEX IF NOT EXISTS lgd_districts_geom_idx ON lgd_districts USING gist(geom);
CREATE INDEX IF NOT EXISTS lgd_districts_centroid_idx ON lgd_districts USING gist(centroid);

-- Join table linking event extractions to normalized LGD district codes
CREATE TABLE IF NOT EXISTS event_districts_mapping (
    event_id VARCHAR(100) REFERENCES event_extractions(event_id) ON DELETE CASCADE,
    lgd_code INT REFERENCES lgd_districts(lgd_code) ON DELETE CASCADE,
    PRIMARY KEY (event_id, lgd_code)
);

-- 3. Table for storing hydro-meteorological verification results
CREATE TABLE IF NOT EXISTS validation_results (
    validation_id SERIAL PRIMARY KEY,
    event_id VARCHAR(100) REFERENCES event_extractions(event_id) ON DELETE CASCADE,
    is_validated BOOLEAN DEFAULT FALSE,
    validation_method VARCHAR(100) NOT NULL, -- e.g., 'IMD_0.25_Grid_Percentile', 'RSMC_Cyclone_Best_Track'
    
    -- Physical grid observations mapped during verification
    observed_peak_rainfall_mm NUMERIC(6, 2),
    climatological_p95_threshold NUMERIC(6, 2),
    haversine_displacement_km NUMERIC(6, 2),
    observed_temp_anomaly_celsius NUMERIC(4, 2),
    satellite_correlation_r NUMERIC(4, 3),
    river_stage_danger_level_breach_meters NUMERIC(5, 2),
    
    -- Overall metrics
    validation_confidence NUMERIC(3, 2) CHECK (validation_confidence >= 0.0 AND validation_confidence <= 1.0),
    validation_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexing for validation queries
CREATE INDEX IF NOT EXISTS idx_validation_results_event ON validation_results(event_id);
CREATE INDEX IF NOT EXISTS idx_validation_results_status ON validation_results(is_validated);
