-- -- app/services/database/schema.sql

-- -- Core entities
-- CREATE TABLE IF NOT EXISTS sessions (
--     id TEXT PRIMARY KEY,
--     type TEXT NOT NULL,  -- 'single' or 'batch'
--     name TEXT NOT NULL,
--     description TEXT,
--     status TEXT DEFAULT 'active',
    
--     -- For single mode
--     dataset_id TEXT,
    
--     -- Current state (mutable)
--     current_inputs JSON,
--     current_results JSON,
    
--     -- Change tracking
--     grid_hash TEXT,  -- Hash of grid when last calculated
--     inputs_hash TEXT,  -- Hash of inputs when last calculated
    
--     -- Timestamps
--     created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
--     updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
--     last_calculated_at TIMESTAMP,
    
--     FOREIGN KEY (dataset_id) REFERENCES datasets(id)
-- );

-- CREATE TABLE IF NOT EXISTS datasets (
--     id TEXT PRIMARY KEY,
--     file_path TEXT NOT NULL,
--     row_count INTEGER,
--     col_count INTEGER,
--     source_filename TEXT,
--     headers JSON,
--     row_labels JSON,
--     grid_hash TEXT,  -- Current hash of grid data
--     created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
--     updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
-- );

-- -- Simplified analysis table - stores immutable calculation snapshots
-- CREATE TABLE IF NOT EXISTS analyses (
--     id TEXT PRIMARY KEY,
--     type TEXT NOT NULL,  -- 'corrosion_lml', 'fatigue', 'stress', etc.
--     session_id TEXT NOT NULL,
--     dataset_id TEXT NOT NULL,
    
--     -- Store complete state as JSON (no more pickle files)
--     inputs JSON NOT NULL,
--     results JSON NOT NULL,
--     grid_hash TEXT NOT NULL,  -- Grid state at calculation time
    
--     -- Summary for quick queries
--     summary JSON,
    
--     status TEXT DEFAULT 'complete',
--     error_message TEXT,
    
--     -- Timestamps
--     started_at TIMESTAMP,
--     completed_at TIMESTAMP,
--     duration_seconds REAL,
--     created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
--     FOREIGN KEY (session_id) REFERENCES sessions(id),
--     FOREIGN KEY (dataset_id) REFERENCES datasets(id)
-- );

-- -- Analysis-specific results (for querying/reporting)
-- CREATE TABLE IF NOT EXISTS corrosion_lml_results (
--     analysis_id TEXT PRIMARY KEY,
--     ep_remaining_life REAL,
--     ip_remaining_life REAL,
--     cf_bottom_remaining_life REAL,
--     cf_top_remaining_life REAL,
--     min_remaining_life REAL,
    
--     FOREIGN KEY (analysis_id) REFERENCES analyses(id)
-- );

-- -- Input presets that can be reused
-- CREATE TABLE IF NOT EXISTS input_presets (
--     id TEXT PRIMARY KEY,
--     name TEXT NOT NULL,
--     description TEXT,
--     inputs JSON NOT NULL,
--     created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
-- );

-- -- Batch mode items
-- CREATE TABLE IF NOT EXISTS batch_items (
--     id TEXT PRIMARY KEY,
--     session_id TEXT NOT NULL,
--     dataset_id TEXT NOT NULL,
--     filename TEXT NOT NULL,
--     display_order INTEGER,
    
--     -- Current state for this item
--     current_inputs JSON,
--     current_results JSON,
--     grid_hash TEXT,
--     inputs_hash TEXT,
    
--     -- Status tracking
--     status TEXT DEFAULT 'pending',  -- 'pending', 'calculated', 'needs_recalc'
--     last_calculated_at TIMESTAMP,
    
--     -- Preset management
--     input_preset_id TEXT,
    
--     FOREIGN KEY (session_id) REFERENCES sessions(id),
--     FOREIGN KEY (dataset_id) REFERENCES datasets(id),
--     FOREIGN KEY (input_preset_id) REFERENCES input_presets(id)
-- );

-- -- Indexes
-- CREATE INDEX IF NOT EXISTS idx_sessions_type ON sessions(type);
-- CREATE INDEX IF NOT EXISTS idx_sessions_status ON sessions(status);
-- CREATE INDEX IF NOT EXISTS idx_sessions_dataset ON sessions(dataset_id);
-- CREATE INDEX IF NOT EXISTS idx_analyses_type ON analyses(type);
-- CREATE INDEX IF NOT EXISTS idx_analyses_session ON analyses(session_id);
-- CREATE INDEX IF NOT EXISTS idx_analyses_dataset ON analyses(dataset_id);
-- CREATE INDEX IF NOT EXISTS idx_batch_items_session ON batch_items(session_id);
-- CREATE INDEX IF NOT EXISTS idx_batch_items_status ON batch_items(status);

-- -- Triggers to update timestamps
-- CREATE TRIGGER IF NOT EXISTS update_sessions_timestamp 
-- AFTER UPDATE ON sessions
-- BEGIN
--     UPDATE sessions SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
-- END;

-- CREATE TRIGGER IF NOT EXISTS update_datasets_timestamp 
-- AFTER UPDATE ON datasets
-- BEGIN
--     UPDATE datasets SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
-- END;


-- app/services/database/schema.sql

-- Core entities
CREATE TABLE IF NOT EXISTS sessions (
    id TEXT PRIMARY KEY,
    type TEXT NOT NULL,  -- 'single' only (batch moved to separate table)
    name TEXT NOT NULL,
    description TEXT,
    status TEXT DEFAULT 'active',
    
    -- Dataset link
    dataset_id TEXT,
    
    -- Link back to batch if opened from batch
    source_batch_item_id TEXT,  -- NEW: Links to batch_items if created from batch
    
    -- Current state (mutable)
    current_inputs JSON,
    current_results JSON,
    
    -- Change tracking
    grid_hash TEXT,
    inputs_hash TEXT,
    last_calc_input_hash TEXT,

    -- Timestamps
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_calculated_at TIMESTAMP,
    
    FOREIGN KEY (dataset_id) REFERENCES datasets(id)
);

-- ALTER TABLE sessions ADD COLUMN last_calc_input_hash TEXT;

-- NEW: Separate batch sessions table
CREATE TABLE IF NOT EXISTS batch_sessions (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT,
    status TEXT DEFAULT 'active',  -- 'active', 'completed', 'archived'
    
    -- Batch-level settings
    default_inputs JSON,
    run_analyses JSON,  -- Which analyses to run (collapse, burst, etc)
    
    -- Statistics (updated after runs)
    total_items INTEGER DEFAULT 0,
    completed_items INTEGER DEFAULT 0,
    failed_items INTEGER DEFAULT 0,
    
    -- Timestamps
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_run_at TIMESTAMP
);

-- MODIFIED: Batch items now reference batch_sessions
CREATE TABLE IF NOT EXISTS batch_items (
    id TEXT PRIMARY KEY,
    batch_session_id TEXT NOT NULL,  -- Changed from session_id
    dataset_id TEXT NOT NULL,
    filename TEXT NOT NULL,
    display_order INTEGER,
    
    -- Which preset this item uses
    preset_name TEXT DEFAULT 'default',
    
    -- Status tracking
    status TEXT DEFAULT 'pending',  -- 'pending', 'complete', 'error'
    
    -- Analysis results reference
    last_analysis_id TEXT,
    results_summary JSON,  -- Quick access to key metrics
    error_message TEXT,
    
    -- Compression tracking
    is_compressed INTEGER DEFAULT 0,
    compressed_at TIMESTAMP,
    original_grid_size TEXT,
    compressed_grid_size TEXT,

    -- Timestamps
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP,
    
    FOREIGN KEY (batch_session_id) REFERENCES batch_sessions(id) ON DELETE CASCADE,
    FOREIGN KEY (dataset_id) REFERENCES datasets(id),
    FOREIGN KEY (last_analysis_id) REFERENCES analyses(id)
);

-- NEW: Batch-specific input presets
CREATE TABLE IF NOT EXISTS batch_presets (
    id TEXT PRIMARY KEY,
    batch_session_id TEXT NOT NULL,
    name TEXT NOT NULL,
    inputs JSON NOT NULL,
    is_default INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (batch_session_id) REFERENCES batch_sessions(id) ON DELETE CASCADE,
    UNIQUE(batch_session_id, name)
);

CREATE TABLE IF NOT EXISTS datasets (
    id TEXT PRIMARY KEY,
    file_path TEXT NOT NULL,
    row_count INTEGER,
    col_count INTEGER,
    source_filename TEXT,
    headers JSON,
    row_labels JSON,
    grid_hash TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- MODIFIED: analyses table can have null session_id (for batch processing)
CREATE TABLE IF NOT EXISTS analyses (
    id TEXT PRIMARY KEY,
    type TEXT NOT NULL,
    session_id TEXT,  -- Can be NULL for batch processing
    dataset_id TEXT NOT NULL,
    
    -- Reference to batch item if from batch
    batch_item_id TEXT,
    
    -- Store complete state as JSON
    inputs JSON NOT NULL,
    results JSON NOT NULL,
    grid_hash TEXT NOT NULL,
    window_metadata JSON,
    -- Summary for quick queries
    summary JSON,
    
    status TEXT DEFAULT 'complete',
    error_message TEXT,
    
    -- Timestamps
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    duration_seconds REAL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (session_id) REFERENCES sessions(id),
    FOREIGN KEY (dataset_id) REFERENCES datasets(id),
    FOREIGN KEY (batch_item_id) REFERENCES batch_items(id)
);

-- Analysis-specific results (unchanged)
CREATE TABLE IF NOT EXISTS corrosion_lml_results (
    analysis_id TEXT PRIMARY KEY,
    ep_remaining_life REAL,
    ip_remaining_life REAL,
    cf_bottom_remaining_life REAL,
    cf_top_remaining_life REAL,
    min_remaining_life REAL,
    
    FOREIGN KEY (analysis_id) REFERENCES analyses(id)
);

-- Global input presets (unchanged)
CREATE TABLE IF NOT EXISTS input_presets (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT,
    inputs JSON NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS schema_version (
    version INTEGER PRIMARY KEY,
    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    description TEXT
);


-- Indexes
CREATE INDEX IF NOT EXISTS idx_sessions_type ON sessions(type);
CREATE INDEX IF NOT EXISTS idx_sessions_status ON sessions(status);
CREATE INDEX IF NOT EXISTS idx_sessions_dataset ON sessions(dataset_id);
CREATE INDEX IF NOT EXISTS idx_sessions_batch_item ON sessions(source_batch_item_id);
CREATE INDEX IF NOT EXISTS idx_sessions_status_updated ON sessions(status, updated_at DESC);

CREATE INDEX IF NOT EXISTS idx_batch_sessions_status ON batch_sessions(status);
CREATE INDEX IF NOT EXISTS idx_batch_items_batch ON batch_items(batch_session_id);
CREATE INDEX IF NOT EXISTS idx_batch_items_status ON batch_items(status);
CREATE INDEX IF NOT EXISTS idx_batch_presets_batch ON batch_presets(batch_session_id);

CREATE INDEX IF NOT EXISTS idx_analyses_type ON analyses(type);
CREATE INDEX IF NOT EXISTS idx_analyses_session ON analyses(session_id);
CREATE INDEX IF NOT EXISTS idx_analyses_dataset ON analyses(dataset_id);
CREATE INDEX IF NOT EXISTS idx_analyses_batch_item ON analyses(batch_item_id);
CREATE INDEX IF NOT EXISTS idx_analyses_windows ON analyses(id) WHERE window_metadata IS NOT NULL;

CREATE INDEX IF NOT EXISTS idx_datasets_id ON datasets(id);

CREATE INDEX idx_analyses_windows ON analyses(id) WHERE window_metadata IS NOT NULL;

-- Triggers to update timestamps
CREATE TRIGGER IF NOT EXISTS update_sessions_timestamp 
AFTER UPDATE ON sessions
BEGIN
    UPDATE sessions SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
END;

CREATE TRIGGER IF NOT EXISTS update_batch_sessions_timestamp 
AFTER UPDATE ON batch_sessions
BEGIN
    UPDATE batch_sessions SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
END;

CREATE TRIGGER IF NOT EXISTS update_datasets_timestamp 
AFTER UPDATE ON datasets
BEGIN
    UPDATE datasets SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
END;

