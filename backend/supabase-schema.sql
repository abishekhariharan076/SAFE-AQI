-- Supabase PostgreSQL Schema for Air Quality System
-- Run this in your Supabase project's SQL Editor

-- ============== Enable UUID Extension ==============
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ============== AQI Readings Table ==============
CREATE TABLE IF NOT EXISTS aqi_readings (
    id BIGSERIAL PRIMARY KEY,
    location_id VARCHAR(255) NOT NULL,
    location_name VARCHAR(255) NOT NULL,
    aqi_value INTEGER NOT NULL CHECK (aqi_value >= 0 AND aqi_value <= 500),
    aqi_category VARCHAR(50) NOT NULL,
    pm25 DECIMAL(10, 2),
    pm10 DECIMAL(10, 2),
    o3 DECIMAL(10, 2),
    no2 DECIMAL(10, 2),
    so2 DECIMAL(10, 2),
    co DECIMAL(10, 2),
    timestamp TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Index for efficient location-based queries
CREATE INDEX IF NOT EXISTS idx_aqi_readings_location ON aqi_readings(location_id);
CREATE INDEX IF NOT EXISTS idx_aqi_readings_timestamp ON aqi_readings(timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_aqi_readings_location_timestamp
    ON aqi_readings(location_id, timestamp DESC);

-- ============== Locations Table ==============
CREATE TABLE IF NOT EXISTS locations (
    id BIGSERIAL PRIMARY KEY,
    location_id VARCHAR(255) UNIQUE NOT NULL,
    location_name VARCHAR(255) NOT NULL,
    country VARCHAR(100),
    region VARCHAR(100),
    city VARCHAR(100),
    latitude DECIMAL(10, 8),
    longitude DECIMAL(11, 8),
    is_monitored BOOLEAN DEFAULT true,
    is_non_metropolitan BOOLEAN DEFAULT false,
    metadata JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============== AQI Predictions Table ==============
CREATE TABLE IF NOT EXISTS aqi_predictions (
    id BIGSERIAL PRIMARY KEY,
    location_id VARCHAR(255) NOT NULL,
    current_aqi INTEGER NOT NULL,
    predicted_aqi INTEGER NOT NULL,
    prediction_hours INTEGER NOT NULL,
    confidence DECIMAL(5, 4),
    trend VARCHAR(20) NOT NULL,
    model_version VARCHAR(50),
    generated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_aqi_predictions_location
    ON aqi_predictions(location_id, generated_at DESC);

-- ============== Alerts Table ==============
CREATE TABLE IF NOT EXISTS alerts (
    id BIGSERIAL PRIMARY KEY,
    location_id VARCHAR(255) NOT NULL,
    alert_type VARCHAR(50) NOT NULL,
    severity VARCHAR(20) NOT NULL,
    aqi_value INTEGER NOT NULL,
    aqi_category VARCHAR(50) NOT NULL,
    message TEXT NOT NULL,
    channels_sent JSONB,
    is_acknowledged BOOLEAN DEFAULT false,
    acknowledged_at TIMESTAMPTZ,
    acknowledged_by VARCHAR(255),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_alerts_location ON alerts(location_id);
CREATE INDEX IF NOT EXISTS idx_alerts_created_at ON alerts(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_alerts_severity ON alerts(severity);

-- ============== Filtration Control Logs Table ==============
CREATE TABLE IF NOT EXISTS filtration_logs (
    id BIGSERIAL PRIMARY KEY,
    location_id VARCHAR(255) NOT NULL,
    previous_level VARCHAR(20),
    new_level VARCHAR(20) NOT NULL,
    aqi_trigger INTEGER NOT NULL,
    predicted_aqi INTEGER,
    auto_triggered BOOLEAN DEFAULT true,
    energy_consumption_kwh DECIMAL(10, 4),
    metadata JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_filtration_logs_location
    ON filtration_logs(location_id, created_at DESC);

-- ============== Notification History Table ==============
CREATE TABLE IF NOT EXISTS notification_history (
    id BIGSERIAL PRIMARY KEY,
    alert_id BIGINT REFERENCES alerts(id),
    channel VARCHAR(50) NOT NULL,
    recipient VARCHAR(255) NOT NULL,
    status VARCHAR(20) NOT NULL,
    message_id VARCHAR(255),
    error_message TEXT,
    sent_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_notification_history_alert ON notification_history(alert_id);
CREATE INDEX IF NOT EXISTS idx_notification_history_channel ON notification_history(channel);

-- ============== Row Level Security (RLS) Policies ==============
-- Enable RLS on all tables
ALTER TABLE aqi_readings ENABLE ROW LEVEL SECURITY;
ALTER TABLE locations ENABLE ROW LEVEL SECURITY;
ALTER TABLE aqi_predictions ENABLE ROW LEVEL SECURITY;
ALTER TABLE alerts ENABLE ROW LEVEL SECURITY;
ALTER TABLE filtration_logs ENABLE ROW LEVEL SECURITY;
ALTER TABLE notification_history ENABLE ROW LEVEL SECURITY;

-- Create policy to allow all operations (for development - restrict in production)
CREATE POLICY "Allow all operations on aqi_readings"
    ON aqi_readings FOR ALL USING (true) WITH CHECK (true);

CREATE POLICY "Allow all operations on locations"
    ON locations FOR ALL USING (true) WITH CHECK (true);

CREATE POLICY "Allow all operations on aqi_predictions"
    ON aqi_predictions FOR ALL USING (true) WITH CHECK (true);

CREATE POLICY "Allow all operations on alerts"
    ON alerts FOR ALL USING (true) WITH CHECK (true);

CREATE POLICY "Allow all operations on filtration_logs"
    ON filtration_logs FOR ALL USING (true) WITH CHECK (true);

CREATE POLICY "Allow all operations on notification_history"
    ON notification_history FOR ALL USING (true) WITH CHECK (true);

-- ============== Functions & Triggers ==============

-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Apply updated_at trigger to tables
CREATE TRIGGER update_aqi_readings_updated_at
    BEFORE UPDATE ON aqi_readings
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_locations_updated_at
    BEFORE UPDATE ON locations
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- ============== Sample Data (Optional - for testing) ==============
-- Uncomment to insert sample locations for non-metropolitan regions

/*
INSERT INTO locations (location_id, location_name, country, region, is_non_metropolitan) VALUES
    ('loc_rural_001', 'Rural District A', 'Country', 'Region North', true),
    ('loc_rural_002', 'Small Town B', 'Country', 'Region South', true),
    ('loc_rural_003', 'Village C', 'Country', 'Region East', true),
    ('loc_rural_004', 'Countryside D', 'Country', 'Region West', true);
*/

-- ============== Comments ==============
COMMENT ON TABLE aqi_readings IS 'Stores real-time and historical AQI readings from IQAir API';
COMMENT ON TABLE locations IS 'Monitored locations with geographic metadata';
COMMENT ON TABLE aqi_predictions IS 'ML-generated AQI predictions for proactive alerts';
COMMENT ON TABLE alerts IS 'Triggered alerts based on AQI thresholds';
COMMENT ON TABLE filtration_logs IS 'Automated filtration control action logs';
COMMENT ON TABLE notification_history IS 'History of sent notifications across all channels';
