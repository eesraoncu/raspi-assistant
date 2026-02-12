# -*- coding: utf-8 -*-
# core/soil_sensor_capacitive.py

import RPi.GPIO as GPIO
import time
from database.db import Database

db = Database()

SOIL_SENSOR_PIN = 23  

class SoilSensorCapacitive:
    def __init__(self, pin=SOIL_SENSOR_PIN):
        
        self.pin = pin
        GPIO.setmode(GPIO.BCM)
        
        self.dry_value = int(db.get_setting("soil_dry_value") or "50000")
        self.wet_value = int(db.get_setting("soil_wet_value") or "10000")
        
        print(f"[SOIL] Kapasitif toprak nem sensörü GPIO {pin}'de başlatıldı")
        print(f"[SOIL] Kalibrasyon: Kuru={self.dry_value}, Nemli={self.wet_value}")
            def _charge_time(self):
        
        GPIO.setup(self.pin, GPIO.OUT)
        GPIO.output(self.pin, GPIO.LOW)
        time.sleep(0.1)  
        
        GPIO.setup(self.pin, GPIO.IN)
        
        start_time = time.time()
        timeout = 1.0  # 1 saniye timeout
        
        while GPIO.input(self.pin) == GPIO.LOW:
            if time.time() - start_time > timeout:
                return 999999  
        
        charge_time = (time.time() - start_time) * 1_000_000  # Mikrosaniye
        return int(charge_time)
    
    def read_raw(self):
        
        readings = []
        for _ in range(5):
            readings.append(self._charge_time())
            time.sleep(0.01)
        
        readings.sort()
        avg = sum(readings[1:-1]) / len(readings[1:-1])
        
        return int(avg)
            def read_percentage(self):
        
        raw = self.read_raw()
       
        if raw <= self.wet_value:
            percentage = 100.0
        elif raw >= self.dry_value:
            percentage = 0.0
        else:
            # Linear interpolasyon (ters oran)
            percentage = 100 * (1 - (raw - self.wet_value) / (self.dry_value - self.wet_value))
        
        percentage = max(0.0, min(100.0, percentage))
        
        db.add_sensor_value("soil", percentage)
        
        print(f"[SOIL] Ham: {raw}, Nem: {percentage:.1f}%")
        
        return percentage
    
    def is_dry(self, threshold=30):
       
        percentage = self.read_percentage()
        return percentage < threshold
    
    def calibrate_dry(self):
       
        print("KURU toprak kalibrasyonu başlıyor...")
        print("Sensörü tamamen kuru toprağa yerleştirin.")
        time.sleep(3)
        
        readings = []
        for i in range(10):
            raw = self.read_raw()
            readings.append(raw)
            print(f"  Okuma {i+1}/10: {raw}")
            time.sleep(0.5)
        
        avg = sum(readings) / len(readings)
        self.dry_value = int(avg)
        
        db.set_setting("soil_dry_value", str(self.dry_value))
        print(f"? KURU değer kaydedildi: {self.dry_value}")
    
    def calibrate_wet(self):
        print("ISLAK toprak kalibrasyonu başlıyor...")
        print("Sensörü iyice ıslanmış toprağa yerleştirin.")
        time.sleep(3)
        
        readings = []
        for i in range(10):
            raw = self.read_raw()
            readings.append(raw)
            print(f"  Okuma {i+1}/10: {raw}")
            time.sleep(0.5)
        
        avg = sum(readings) / len(readings)
        self.wet_value = int(avg)
        
        db.set_setting("soil_wet_value", str(self.wet_value))
        print(f"? ISLAK değer kaydedildi: {self.wet_value}")
    
    def cleanup(self):
        """GPIO pinini temizler"""
        GPIO.cleanup(self.pin)
# Test ve kalibrasyon script'i
if __name__ == "__main__":
    import sys
    
    sensor = SoilSensorCapacitive()
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "calibrate-dry":
            sensor.calibrate_dry()
        elif sys.argv[1] == "calibrate-wet":
            sensor.calibrate_wet()
        else:
            print("Kullanım:")
            print("  python soil_sensor_capacitive.py calibrate-dry")
            print("  python soil_sensor_capacitive.py calibrate-wet")
    else:
        print("Toprak nem sensörü testi başladı (Ctrl+C ile çıkış)")
        print("=" * 50)
        
        try:
            while True:
                percentage = sensor.read_percentage()
                
                if sensor.is_dry():
                    print(f"??  KURU - Sulama gerekiyor! ({percentage:.1f}%)")
                elif percentage > 70:
                    print(f"?? ÇOK ISLAK ({percentage:.1f}%)")
                else:
                    print(f"? NEMLİ - iyi durumda ({percentage:.1f}%)")
                
                time.sleep(2)
        
        except KeyboardInterrupt:
            print("\nTest sonlandırıldı")
            sensor.cleanup()

