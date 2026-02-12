from PyQt6.QtCore import QObject, pyqtSignal, pyqtSlot
import subprocess
from database.db import Database
from config.settings import (
    WHISPER_TIMEOUT_SECONDS,
    WHISPER_DURATION_SEC,
    WHISPER_MODEL,
    WHISPER_DEVICE_INDEX,
)

db = Database()

VENV_PYTHON = "/home/pi/raspi_assistant/venv/bin/python3"
WHISPER_CLIENT_SCRIPT = "/home/pi/whisper/whisper_client.py"  
WHISPER_SOCKET = "/tmp/whisper_server.sock"

def build_whisper_cmd():
    return [
        VENV_PYTHON,
        WHISPER_CLIENT_SCRIPT,
        "--device",
        str(WHISPER_DEVICE_INDEX),
        "--duration",
        str(WHISPER_DURATION_SEC),
        "--socket",
        WHISPER_SOCKET,
    ]

class VoiceWorker(QObject):
    text_ready = pyqtSignal(str)

    @pyqtSlot()
    def ask_once(self):
        import os
        import shutil
        import time
        
        start_time = time.time()
        print(f"[DEBUG] Whisper işlemi başlıyor... (Zaman: {time.strftime('%H:%M:%S')})")
        
        try:
            cmd = build_whisper_cmd()
            print(f"[DEBUG] Whisper komutu: {' '.join(cmd)}")
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                encoding='utf-8',
                timeout=WHISPER_TIMEOUT_SECONDS,
            )
            
            elapsed = time.time() - start_time
            print(f"[DEBUG] Whisper işlemi tamamlandı ({elapsed:.2f} saniye)")
            
            for line in result.stdout.splitlines():
                if "Audio written to" in line:
                    import re
                    match = re.search(r'/tmp/[^\s]+\.wav', line)
                    if match:
                        tmp_file = match.group(0)
                        debug_file = "/tmp/voice_debug_last.wav"
                        try:
                            shutil.copy(tmp_file, debug_file)
                            print(f"[DEBUG] Kayıt kopyalandı: {debug_file}")
                            print(f"[DEBUG] Dinlemek için: aplay {debug_file}")
                        except:
                            pass
            
            print(f"[DEBUG] Whisper stdout:\n{result.stdout}")
            if result.stderr:
                print(f"[DEBUG] Whisper stderr:\n{result.stderr}")
            
            output = result.stdout.splitlines()

            # ---- TEXT EXTRACTION ----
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
            
            print(f"[DEBUG] Çıkarılan metin: '{text}' (Uzunluk: {len(text)} karakter)")

            if text:
                db.log("VOICE_TEXT", text)
                self.text_ready.emit(text)
            else:
                print("[DEBUG] Metin boş, kayıt dosyasını aplay ile dinle!")
                self.text_ready.emit("")

        except subprocess.TimeoutExpired:
            elapsed = time.time() - start_time
            db.log("VOICE_ERROR", f"Whisper komutu zaman aşımına uğradı ({elapsed:.2f}s)")
            print(f"[DEBUG] ? TIMEOUT! ({elapsed:.2f} saniye)")
            self.text_ready.emit("")
        except Exception as e:
            elapsed = time.time() - start_time
            db.log("VOICE_ERROR", str(e))
            print(f"[DEBUG] Exception ({elapsed:.2f}s): {e}")
            import traceback
            traceback.print_exc()            
            self.text_ready.emit("")
