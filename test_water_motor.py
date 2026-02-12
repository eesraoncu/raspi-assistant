#!/usr/bin/env python3

import RPi.GPIO as GPIO
import time
import sys

RELAY_PIN = 17

TEST_DURATION = 5

def test_water_motor():
    try:
        print("=" * 50)
        print("SU MOTORU TEST SCRIPTI")
        print("=" * 50)
        print(f"GPIO Pin: {RELAY_PIN} (BCM)")
        print(f"Fiziksel Pin: 11")
        print(f"Test süresi: {TEST_DURATION} saniye")
        print("-" * 50)
        
        # GPIO kurulumu
        GPIO.setmode(GPIO.BCM)
        GPIO.setwarnings(False)
        GPIO.setup(RELAY_PIN, GPIO.OUT)
        
        GPIO.output(RELAY_PIN, GPIO.LOW)
        print("? GPIO hazır")
        print("\n3 saniye içinde motor çalışacak...")
        time.sleep(1)
        print("3...")
        time.sleep(1)
        print("2...")
        time.sleep(1)
        print("1...")
        time.sleep(1)
        
        print("\n?? MOTOR AÇILIYOR...")
        GPIO.output(RELAY_PIN, GPIO.HIGH)
        print("? Röle HIGH konumunda")
        print(f"??  {TEST_DURATION} saniye bekliyor...")
        
        for i in range(TEST_DURATION):
            time.sleep(1)
            print(f"   {i+1}/{TEST_DURATION} saniye...")
        
        # Motoru kapat
        print("\n?? MOTOR KAPATILIYOR...")
        GPIO.output(RELAY_PIN, GPIO.LOW)
        print("? Röle LOW konumunda")
        
        print("\n" + "=" * 50)
        print("TEST TAMAMLANDI!")
        print("=" * 50)
        print("\nMotor çalıştı mı?")
        print("  [?] Evet: Motor düzgün çalışıyor")
        print("  [?] Hayır: Bağlantıları kontrol edin:")
        print("      - GPIO 17 (Pin 11) -> Röle IN2")
        print("      - 5V (Pin 2) -> Röle VCC")
        print("      - GND (Pin 25) -> Röle GND")
        
    except KeyboardInterrupt:
        print("\n\n??  Test iptal edildi!")
        GPIO.output(RELAY_PIN, GPIO.LOW)
        
    except Exception as e:
        print(f"\n? HATA: {e}")
        
    finally:
        # Temizlik
        GPIO.cleanup()
        print("\n? GPIO temizlendi")

if __name__ == "__main__":
    print("\n??  DİKKAT: Motor susuz çalışmamalı!")
    print("Motor bağlantısında su olduğundan emin olun.\n")
    
    response = input("Devam etmek istiyor musunuz? (e/h): ").lower()
    
    if response == 'e' or response == 'evet':
        test_water_motor()
    else:
        print("Test iptal edildi.")
        sys.exit(0)

