import sqlite3
import os

DB_PATH = "/home/pi/raspi_assistant/database/assistant.db"
SCHEMA_PATH = "/home/pi/raspi_assistant/database/schema.sql"


class Database:
    def __init__(self):
        db_exists = os.path.exists(DB_PATH)

        self.conn = sqlite3.connect(DB_PATH, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.cursor = self.conn.cursor()

        if not db_exists:
            self._initialize_schema()

   
    def _initialize_schema(self):
        print("[DB] ilk kurulum: schema.sql çalıştırılıyor...")
        with open(SCHEMA_PATH, "r") as f:
            sql_script = f.read()
            self.cursor.executescript(sql_script)
            self.conn.commit()
        print("[DB] Schema oluşturuldu.")

    # -----------------------------------------------------
    # LOG EKLEME
    # -----------------------------------------------------
    def log(self, event_type: str, message: str = ""):
        self.cursor.execute(
            "INSERT INTO system_logs (event_type, message) VALUES (?, ?)",
            (event_type, message)
        )
        self.conn.commit()
        print(f"[DB] LOG -> {event_type}: {message}")

   
    def add_sensor_value(self, sensor_type: str, value: float):
        self.cursor.execute(
            "INSERT INTO sensor_data (sensor_type, value) VALUES (?, ?)",
            (sensor_type, value)
        )
        self.conn.commit()
        print(f"[DB] SENSOR -> {sensor_type}: {value}")

    # -----------------------------------------------------
    # AYAR OKUMA
    # -----------------------------------------------------
    def get_setting(self, key: str):
        self.cursor.execute(
            "SELECT value FROM system_settings WHERE key=?", (key,)
        )
        row = self.cursor.fetchone()
        return row["value"] if row else None

    # -----------------------------------------------------
    # AYAR YAZMA
    # -----------------------------------------------------
    def set_setting(self, key: str, value: str):
        self.cursor.execute(
            "INSERT INTO system_settings (key, value) VALUES (?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
            (key, value),
        )
        self.conn.commit()
            

    
    def get_logs(self, limit=50):
        self.cursor.execute(
            "SELECT * FROM system_logs ORDER BY id DESC LIMIT ?", (limit,)
        )
        return self.cursor.fetchall()

    def get_event_minutes(self, event_type: str, days: int = 7):
        self.cursor.execute(
            """
            SELECT 
                CAST(strftime('%H', timestamp) AS INTEGER) AS hour,
                CAST(strftime('%M', timestamp) AS INTEGER) AS minute
            FROM system_logs
            WHERE event_type = ?
              AND timestamp >= datetime('now', ?)
            """,
            (event_type, f"-{days} day"),
        )
        rows = self.cursor.fetchall()
        return [(row["hour"] * 60) + row["minute"] for row in rows]

    # -----------------------------------------------------
    # DB KAPAMA
    # -----------------------------------------------------
    def close(self):
        self.conn.close()
