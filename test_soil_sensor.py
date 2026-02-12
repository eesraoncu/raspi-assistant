#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import time
from core import gpio_control

def test_digital_sensor():
    print("=" * 60)
    print("TOPRAK NEM SENSÖRÜ TEST PROGRAMI")
    print("=" * 60)
    print()
    print("Test başlatılıyor... (Ctrl+C ile çıkış)")
    print("-" * 60)
    
    try:
        while True:
            is_dry = gpio_control.read_soil_sensor()
            
            if is_dry:
                print("TOPRAK KURU - Sulama gerekiyor!")
                print("   L> Sensör DO pini: HIGH (1)")
            else:
                print("TOPRAK NEMLİ - İyi durumda")
                print("   L> Sensör DO pini: LOW (0)")
            
            print()
            time.sleep(2)
    
    except KeyboardInterrupt:
        print("\n" + "=" * 60)
        print("Test sonlandırıldı")
        print("=" * 60)
        gpio_control.cleanup()


def test_with_auto_watering():
    """Otomatik sulama ile test eder"""
    print("=" * 60)
    print("OTOMATİK SULAMA TEST PROGRAMI")
    print("=" * 60)
    print()
    print("Bu test toprak kuruysa otomatik olarak sulama başlatır.")
    print("Test başlatılıyor... (Ctrl+C ile çıkış)")
    print("-" * 60)
    
    try:
        watering = False
        
        while True:
            is_dry = gpio_control.read_soil_sensor()
            
            if is_dry and not watering:
                print("?? TOPRAK KURU - Sulama başlatılıyor...")
                gpio_control.water_on()
                watering = True
            
            elif not is_dry and watering:
                print("?? TOPRAK NEMLENDİ - Sulama durduruluyor...")
                gpio_control.water_off()
                watering = False
            
            elif is_dry and watering:
                print("?? Sulama devam ediyor...")
            
            else:
                print("? Toprak nemli - Sulama gerekmiyor")
            
            print()
            time.sleep(3)
    
    except KeyboardInterrupt:
        print("\n" + "=" * 60)
        print("Test sonlandırıldı")
        if watering:
            print("Sulama durduruluyor...")
            gpio_control.water_off()
        print("=" * 60)
        gpio_control.cleanup()


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "auto":
        test_with_auto_watering()
    else:
        print()
        print("Kullanım:")
        print(f"  python {sys.argv[0]}        # Sadece sensör testi")
        print(f"  python {sys.argv[0]} auto   # Otomatik sulama testi")
        print()
        
        choice = input("Hangi test? (1=Sensör, 2=Otomatik sulama): ").strip()
        
        if choice == "2":
            test_with_auto_watering()
        else:
            test_digital_sensor()

