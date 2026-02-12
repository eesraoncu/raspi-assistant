-- LOG TABLOSU
CREATE TABLE IF NOT EXISTS system_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    event_type TEXT NOT NULL,
    message TEXT
);

CREATE TABLE IF NOT EXISTS sensor_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    sensor_type TEXT NOT NULL,
    value REAL
);

CREATE TABLE IF NOT EXISTS system_settings (
    key TEXT PRIMARY KEY,
    value TEXT
);

INSERT OR IGNORE INTO system_settings (key, value) VALUES ('soil_dry_value', '1000');
INSERT OR IGNORE INTO system_settings (key, value) VALUES ('soil_wet_value', '26000');

INSERT OR IGNORE INTO system_settings (key, value) VALUES ('gpio_lamp', '17');
INSERT OR IGNORE INTO system_settings (key, value) VALUES ('gpio_water', '27');
INSERT OR IGNORE INTO system_settings (key, value) VALUES ('gpio_tv', '22');
