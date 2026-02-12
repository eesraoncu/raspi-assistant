#!/usr/bin/env python3

import subprocess
import sys
import os
import re
from config.settings import (
    WHISPER_TIMEOUT_SECONDS,
    WHISPER_DURATION_SEC,
    WHISPER_MODEL,
    WHISPER_DEVICE_INDEX,
)

VENV_PYTHON = "/home/pi/raspi_assistant/venv/bin/python3"
WHISPER_SCRIPT = "/home/pi/whisper/whisper_record.py"

def list_audio_devices():
    """ALSA cihazlarýný listele"""
    print("\n Mevcut ALSA Mikrofon Cihazları:")
    print("-" * 60)
    try:
        result = subprocess.run(
            ["arecord", "-l"],
            capture_output=True,
            text=True,
            timeout=5
        )
        print(result.stdout)
        
        lines = result.stdout.splitlines()
        devices = []
        for line in lines:
            if "card" in line.lower() and "device" in line.lower():
                match = re.search(r'card (\d+).*device (\d+)', line)
                if match:
                    card = int(match.group(1))
                    device = int(match.group(2))
                    # ALSA device index = card * 16 + device
                    alsa_index = card * 16 + device
                    devices.append((card, device, alsa_index))
                    print(f"  ALSA Index: {alsa_index} (card {card}, device {device})")
        return devices
    except Exception as e:
        print(f"Hata: {e}")
        return []


def build_whisper_cmd(device_index=None, save_file=None):
    cmd = [
        VENV_PYTHON,
        WHISPER_SCRIPT,
        "--device",
        str(device_index if device_index is not None else WHISPER_DEVICE_INDEX),
        "--duration",
        str(WHISPER_DURATION_SEC),
        "--model",
        WHISPER_MODEL,
        "--lang",
        "tr",
    ]
    if save_file:
        cmd.extend(["--output", save_file])
    return cmd


def test_voice(device_index=None, save_audio=False):
    device_idx = device_index if device_index is not None else WHISPER_DEVICE_INDEX
    audio_file = "/tmp/test_voice.wav" if save_audio else None
    
    print("=" * 60)
    print("Mikrofon Test Başlatılıyor...")
    print(f"Cihaz Index: {device_idx}")
    print(f"Kayıt Süresi: {WHISPER_DURATION_SEC} saniye")
    print(f"Model: {WHISPER_MODEL}")
    if save_audio:
        print(f"Kayıt dosyası: {audio_file}")
    print("=" * 60)
    print(f"\n?? {WHISPER_DURATION_SEC} saniye konuş...\n")
    
    try:
        result = subprocess.run(
            build_whisper_cmd(device_index=device_idx, save_file=audio_file),
            capture_output=True,
            text=True,
            timeout=WHISPER_TIMEOUT_SECONDS,
        )

        print("\n--- Whisper Çıktısı ---")
        print(result.stdout)
        if result.stderr:
            print("\n--- Hata Mesajları ---")
            print(result.stderr)

        recorded_file = None
        for line in result.stdout.splitlines():
            if "Audio written to" in line:
                match = re.search(r'/tmp/[^\s]+', line)
                if match:
                    recorded_file = match.group(0)
                    break
        
        if save_audio and recorded_file and os.path.exists(recorded_file):
            print(f"\n?? Kayıt dosyası: {recorded_file}")
            print("   Oynatmak için: aplay " + recorded_file)

        output = result.stdout.splitlines()
        text_lines = []
        collecting = False

        for line in output:
            if "Transcription Result" in line:
                collecting = True
                continue

            if not collecting:
                continue
                
                candidate = line.strip()
            if not candidate:
                if text_lines:
                    break
                continue

            if set(candidate) == {"="}:
                if text_lines:
                    break
                continue

            text_lines.append(candidate)

        text = " ".join(text_lines).strip()

        print("\n" + "=" * 60)
        if text:
            print(f"? Algılanan Metin: '{text}'")
        else:
            print("? Metin algılanamadı (sessizlik veya hata)")
            if recorded_file and os.path.exists(recorded_file):
                print(f"\n?? İpucu: Kayıt dosyasını dinle: aplay {recorded_file}")
                print("   Eğer ses duyulmuyorsa, mikrofon cihaz index'i yanlış olabilir.")
        print("=" * 60)

        return text, recorded_file

    except subprocess.TimeoutExpired:
        print("\n? HATA: Whisper komutu zaman aşımına uğradı")
        return None, None
    except FileNotFoundError:
        print(f"\n? HATA: Whisper script bulunamadı: {WHISPER_SCRIPT}")
        print("Lütfen script yolunu kontrol edin.")
        return None, None
    except Exception as e:
        print(f"\n? HATA: {e}")
        return None, None


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("Mikrofon ve Whisper Test Aracı")
    print("=" * 60)
    
    # Cihaz listesini göster
    devices = list_audio_devices()
    
    print("\n" + "=" * 60)
    print("Seçenekler:")
    print("  1 - Varsayılan cihaz ile test (index: {})".format(WHISPER_DEVICE_INDEX))
    print("  2 - Farklı cihaz index'i ile test")
    print("  3 - Kayıt dosyasını kaydet ve test et")
    print("  4 - Cihaz listesini tekrar göster")
    print("  q - Çıkış")
    print("=" * 60)
    
    try:
        while True:
            choice = input("\nSeçiminiz (1-4/q): ").strip().lower()
            
            if choice == 'q':
                break
            elif choice == '1':
                test_voice()
            elif choice == '2':
                try:
                    idx = int(input(f"Kullanılacak cihaz index'i (Şu an: {WHISPER_DEVICE_INDEX}): "))
                    test_voice(device_index=idx, save_audio=True)
                except ValueError:
                    print("? Geçersiz index numarası!")
            elif choice == '3':
                test_voice(save_audio=True)
            elif choice == '4':
                list_audio_devices()
            else:
                print("? Geçersiz seçim!")
                
            print("\n" + "-" * 60)
            input("Devam etmek için Enter'a bas...\n")
            
    except KeyboardInterrupt:
        print("\n\nTest sonlandırıldı.")
        sys.exit(0)


