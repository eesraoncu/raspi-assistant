# -*- coding: utf-8 -*-
# core/smart_watering.py

import time
from PyQt6.QtCore import QTimer, QObject, pyqtSignal
from core import gpio_control
from database.db import Database
from config.settings import SOIL_SENSOR_MODE, SOIL_DRY_THRESHOLD

db = Database()


class SmartWatering(QObject):
    
    # Sinyaller
    soil_status_changed = pyqtSignal(bool, float)  # (is_dry, percentage)
    watering_started = pyqtSignal()
    watering_stopped = pyqtSignal()
    
    def __init__(self, parent=None, check_interval_ms=60000):
        super().__init__(parent)
        
        self.check_interval = check_interval_ms
        self.is_watering = False
        self.last_check_time = 0
        self.sensor_mode = SOIL_SENSOR_MODE
       
        self.sensor = None
        self._init_sensor()
        
        # Timer kurulumu
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.check_soil)
        
        db.log("SMART_WATERING_INIT", f"Akıllı sulama başlatıldı (mod: {self.sensor_mode})")
    
    def _init_sensor(self):
        if self.sensor_mode == "digital":
            self.sensor = None  
            print("[SMART_WATERING] Dijital sensör modu aktif")
                elif self.sensor_mode == "capacitive":
            from core.soil_sensor_capacitive import SoilSensorCapacitive
            self.sensor = SoilSensorCapacitive()
            print("[SMART_WATERING] Kapasitif sensör modu aktif")
        
        elif self.sensor_mode == "ads1115":
            from core.adc_reader import SoilSensor
            self.sensor = SoilSensor()
            print("[SMART_WATERING] ADS1115 sensör modu aktif")
        
        else:
            print(f"[WARNING] Bilinmeyen sensör modu: {self.sensor_mode}")
            self.sensor = None
    
    def start(self):
        if not self.timer.isActive():
            self.timer.start(self.check_interval)
            db.log("SMART_WATERING_START", "Otomatik sulama kontrolü başlatıldı")
            print(f"[SMART_WATERING] Kontrol başlatıldı ({self.check_interval}ms aralıkla)")
    
    def stop(self):
        if self.timer.isActive():
            self.timer.stop()
            if self.is_watering:
                self.stop_watering()
            db.log("SMART_WATERING_STOP", "Otomatik sulama kontrolü durduruldu")
            print("[SMART_WATERING] Kontrol durduruldu")
    
    def check_soil(self):
        try:
            is_dry, percentage = self._read_sensor()
            
            self.soil_status_changed.emit(is_dry, percentage)
            
            current_time = time.time()
            self.last_check_time = current_time
            
            if is_dry and not self.is_watering:
                self.start_watering()
                db.log("AUTO_WATERING_START", f"Toprak kuru algılandı (nem: {percentage:.1f}%)")
            
            elif not is_dry and self.is_watering:
                self.stop_watering()
                db.log("AUTO_WATERING_STOP", f"Toprak ıslandı (nem: {percentage:.1f}%)")
            
            print(f"[SMART_WATERING] Kontrol: {'KURU' if is_dry else 'NEMLİ'} "
                  f"({percentage:.1f}%), Sulama: {'AÇIK' if self.is_watering else 'KAPALI'}")
        
        except Exception as e:
            print(f"[ERROR] Toprak nem kontrolünde hata: {e}")
            db.log("SMART_WATERING_ERROR", str(e))
                def _read_sensor(self):
     
        if self.sensor_mode == "digital":
            # Dijital mod - sadece kuru/nemli
            is_dry = gpio_control.read_soil_sensor()
            percentage = 0.0 if is_dry else 100.0
            return is_dry, percentage
        
        elif self.sensor_mode == "capacitive":
            if self.sensor:
                percentage = self.sensor.read_percentage()
                is_dry = percentage < SOIL_DRY_THRESHOLD
                return is_dry, percentage
        
        elif self.sensor_mode == "ads1115":
            if self.sensor:
                percentage = self.sensor.read_percentage()
                is_dry = percentage < SOIL_DRY_THRESHOLD
                return is_dry, percentage
        
        return False, 50.0
    
    def start_watering(self):
        if not self.is_watering:
            gpio_control.water_on()
            self.is_watering = True
            self.watering_started.emit()
            print("[SMART_WATERING] ?? Sulama BAŞLATILDI")
    
    def stop_watering(self):
        if self.is_watering:
            gpio_control.water_off()
            self.is_watering = False
            self.watering_stopped.emit()
            print("[SMART_WATERING] ?? Sulama DURDURULDU")
    
    def force_check(self):
        """Manuel kontrol tetikle"""
        print("[SMART_WATERING] Manuel kontrol tetiklendi")
        self.check_soil()
    
    def get_status(self):
        is_dry, percentage = self._read_sensor()
        
        return {
            "is_dry": is_dry,
            "percentage": percentage,
            "is_watering": self.is_watering,
            "sensor_mode": self.sensor_mode,
            "last_check": self.last_check_time,
        }

# Test fonksiyonu
if __name__ == "__main__":
    from PyQt6.QtWidgets import QApplication
    import sys
    
    app = QApplication(sys.argv)
    
    smart_water = SmartWatering(check_interval_ms=5000)  # 5 saniyede bir kontrol
    
    def on_status_changed(is_dry, percentage):
        print(f"?? Durum değişti: {'KURU' if is_dry else 'NEMLİ'} ({percentage:.1f}%)")
    
    def on_watering_started():
        print("?? SULAMA BAŞLADI!")
    
    def on_watering_stopped():
        print("?? SULAMA DURDU!")
    
    smart_water.soil_status_changed.connect(on_status_changed)
    smart_water.watering_started.connect(on_watering_started)
    smart_water.watering_stopped.connect(on_watering_stopped)
    
    smart_water.start()
    
    print("=" * 60)
    print("Akıllı Sulama Sistemi Test Modu")
    print("=" * 60)
    print("5 saniyede bir kontrol edilecek...")
    print("Ctrl+C ile çıkış")
    print()
    
    try:
        sys.exit(app.exec())
    except KeyboardInterrupt:
        print("\nTest sonlandırıldı")
        smart_water.stop()
        gpio_control.cleanup()

