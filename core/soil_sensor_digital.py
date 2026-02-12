# -*- coding: utf-8 -*-
# core/soil_sensor_digital.py

import RPi.GPIO as GPIO
from database.db import Database

db = Database()

SOIL_SENSOR_PIN = 23 

class SoilSensorDigital:
    def __init__(self, pin=SOIL_SENSOR_PIN):
        self.pin = pin
        GPIO.setmode(GPIO.BCM)
        GPIO.setup(self.pin, GPIO.IN)
        print(f"[SOIL] Dijital toprak nem sensörü GPIO {pin}'de başlatıldı")
    
    def is_dry(self):

        state = GPIO.input(self.pin)
        is_dry = not bool(state)
        
        percentage = 0 if is_dry else 100
        db.add_sensor_value("soil", percentage)
        
        return is_dry
    
    def get_status(self):
      
        return "KURU" if self.is_dry() else "NEMLİ"
    
    def cleanup(self):
        """GPIO pinini temizler"""
        GPIO.cleanup(self.pin)


# Test fonksiyonu
if __name__ == "__main__":
    import time
    
    sensor = SoilSensorDigital()
    
    print("Toprak nem sensörü testi başladı (Ctrl+C ile çıkış)")
    print("=" * 50)
    
    try:
        while True:
            status = sensor.get_status()
            print(f"Toprak durumu: {status}")
            
            if sensor.is_dry():
                print("??  Sulama gerekiyor!")
            else:
                print("? Toprak nemli")
            
            time.sleep(2)
    
    except KeyboardInterrupt:
        print("\nTest sonlandırıldı")
        sensor.cleanup()

