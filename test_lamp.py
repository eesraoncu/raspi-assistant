#!/usr/bin/env python3


import RPi.GPIO as GPIO
import time
import sys

# GPIO 17 (Pin 11) - Lamba Pini
LAMP_PIN = 27

TEST_DURATION = 3

def test_lamp():
    try:
        print("=" * 50)
        print("LAMBA TEST SCRIPTI")
        print("=" * 50)
        print(f"GPIO Pin: {LAMP_PIN} (BCM)")
        print(f"Fiziksel Pin: 11")
        print(f"Her açma/kapama süresi: {TEST_DURATION} saniye")
        print("-" * 50)
        
        # GPIO kurulumu
        GPIO.setmode(GPIO.BCM)
        GPIO.setwarnings(False)
        GPIO.setup(LAMP_PIN, GPIO.OUT)
        
        GPIO.output(LAMP_PIN, GPIO.LOW)
        print("? GPIO hazır")
        print("\n3 saniye içinde lamba yanacak...")
        time.sleep(1)
        print("3...")
        time.sleep(1)
        print("2...")
        time.sleep(1)
        print("1...")
        time.sleep(1)
        
        print("\n" + "=" * 50)
        print("TEST 1: LAMBA AÇILIYOR")
        print("=" * 50)
        GPIO.output(LAMP_PIN, GPIO.HIGH)
        print("? GPIO HIGH konumunda")
        print("?? Lamba yanıyor mu?")
        
        for i in range(TEST_DURATION):
            time.sleep(1)
            print(f"   {i+1}/{TEST_DURATION} saniye...")
        
        # 2. TEST: Lamba Kapat
        print("\n" + "=" * 50)
        print("TEST 2: LAMBA KAPATILIYOR")
        print("=" * 50)
        GPIO.output(LAMP_PIN, GPIO.LOW)
        print("? GPIO LOW konumunda")
        print("?? Lamba söndü mü?")
        
        for i in range(TEST_DURATION):
            time.sleep(1)
            print(f"   {i+1}/{TEST_DURATION} saniye...")
        
        print("\n" + "=" * 50)
        print("TEST 3: LAMBA TEKRAR AÇILIYOR")
        print("=" * 50)
        GPIO.output(LAMP_PIN, GPIO.HIGH)
        print("? GPIO HIGH konumunda")
        print("?? Lamba tekrar yandı mı?")
        
        for i in range(TEST_DURATION):
            time.sleep(1)
            print(f"   {i+1}/{TEST_DURATION} saniye...")
        
        # Son: Kapat
        print("\n" + "=" * 50)
        print("TEST BİTTİ - LAMBA KAPATILIYOR")
        print("=" * 50)
        GPIO.output(LAMP_PIN, GPIO.LOW)
        print("? GPIO LOW konumunda")
        
        print("\n" + "=" * 50)
        print("TEST TAMAMLANDI!")
        print("=" * 50)
        print("\n?? SONUÇLAR:")
        print("  Lamba 3 kez test edildi:")
        print("    1) Açıldı")
        print("    2) Kapandı")
        print("    3) Tekrar açıldı")
        print("    4) Son kapatma")
        print("\n? BAŞARILI: Lamba her seferinde doğru çalıştıysa")
        print("? BAŞARISIZ: Bağlantıları kontrol edin:")
        print("      - GPIO 17 (Pin 11) -> Lamba pozitif ucu")
        print("      - GND (Pin 25) -> Lamba negatif ucu")
        print("      - Breadboard bağlantıları doğru mu?")
        
    except KeyboardInterrupt:
        print("\n\n??  Test iptal edildi!")
        GPIO.output(LAMP_PIN, GPIO.LOW)
        print("? Lamba kapatıldı")
        
    except Exception as e:
        print(f"\n? HATA: {e}")
        
    finally:
        # Temizlik
        GPIO.cleanup()
        print("\n? GPIO temizlendi")

if __name__ == "__main__":
    print("\n?? LAMBA TEST SCRIPTI")
    print("Bu script lambayı 3 kez açıp kapatarak test edecek.\n")
    
    response = input("Testi başlatmak istiyor musunuz? (e/h): ").lower()
    
    if response == 'e' or response == 'evet':
        test_lamp()
    else:
        print("Test iptal edildi.")
        sys.exit(0)

