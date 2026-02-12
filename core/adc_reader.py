# core/adc_reader.py
import busio
import board
from adafruit_ads1x15.ads1115 import ADS1115, Mode
from adafruit_ads1x15.analog_in import AnalogIn
from database.db import Database

db = Database()

class SoilSensor:
    def __init__(self):
        i2c = busio.I2C(board.SCL, board.SDA)
        self.ads = ADS1115(i2c)
        self.ads.mode = Mode.CONTINUOUS
        self.channel = AnalogIn(self.ads, ADS1115.P0)

    def read_percentage(self):
        raw = self.channel.value

        dry = int(db.get_setting("soil_dry_value"))
        wet = int(db.get_setting("soil_wet_value"))

        pct = (raw - dry) / (wet - dry)
        pct = max(0, min(1, pct)) * 100

        db.add_sensor_value("soil", pct)

        return pct
