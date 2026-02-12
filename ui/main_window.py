# -*- coding: utf-8 -*-
# ui/main_window.py

from PyQt6.QtWidgets import QWidget, QLabel, QVBoxLayout, QHBoxLayout
from PyQt6.QtCore import Qt, QTimer, QThread, QMetaObject
from PyQt6.QtGui import QFont

from core.camera import Camera
from core.microphone import VoiceWorker
from core.tts import speak
from command_system import parse_intent
from core import gpio_control
from database.db import Database
from config.settings import (
    VOICE_ASSISTANT_ENABLED,
    VOICE_POLL_INTERVAL_MS,
    VOICE_POST_TTS_DELAY_MS,
    TTS_ENABLED,
    WHISPER_DURATION_SEC,
    SOIL_AUTO_CHECK_ENABLED,
    SOIL_CHECK_INTERVAL_MS,
)
from core.habit_reminder import HabitReminder


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()

        self.db = Database()
        self.pending_action = None

        self.setWindowTitle("Raspberry Energy Assistant")
        self.setStyleSheet("background-color: #1e1e1e;")
        self.setGeometry(100, 100, 1280, 720)

        # ---- UI setup ----
        main_layout = QVBoxLayout()

        header = QLabel("Akıllı Enerji Asistanı")
        header.setStyleSheet("color: white;")
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header.setFont(QFont("Arial", 20))

        middle = QHBoxLayout()
        # Camera preview
        self.camera_label = QLabel("Kamera başlatılıyor...")
        self.camera_label.setStyleSheet("color: white; border: 1px solid #555;")
        self.camera_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Info + status area
        self.info_label = QLabel("Sistem hazır.")
        self.info_label.setStyleSheet("color: #dddddd; border: 1px solid #555;")
        self.info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.info_label.setFont(QFont("Arial", 16))
        
        middle.addWidget(self.camera_label)
        middle.addWidget(self.info_label)

        footer = QLabel("Komutlar, jestler ve enerji davranışları izleniyor.")
        footer.setStyleSheet("color: #888;")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)

        main_layout.addWidget(header)
        main_layout.addLayout(middle)
        main_layout.addWidget(footer)

        self.setLayout(main_layout)

        # ---- CAMERA (OK / CANCEL GESTURES) ----
        self.camera = Camera(
            self.camera_label,
            on_ok_callback=self.on_ok_detected,
            on_cancel_callback=self.on_cancel_gesture,
        )
        self.camera.start()
        self.db.log("CAMERA_START", "Kamera başlatıldı")

        self.voice_thread = None
        self.voice_timer = None
        self.voice = None
        self.voice_busy = False

        if VOICE_ASSISTANT_ENABLED:
            self._init_voice_assistant()

        # ---- HABIT REMINDER ----
        self.habit_reminder = HabitReminder(
            db=self.db,
            trigger_callback=self.on_habit_trigger,
            parent=self,
        )
        
        self.soil_timer = None
        if SOIL_AUTO_CHECK_ENABLED:
            self._init_soil_monitoring()

        self.db.log("SYSTEM_START", "Arayüz başlatıldı")
    def _init_voice_assistant(self):
        self.voice_thread = QThread(self)
        self.voice = VoiceWorker()
        self.voice.moveToThread(self.voice_thread)
        self.voice.text_ready.connect(self.on_voice_text)

        self.voice_thread.start()
        print("[VOICE] Whisper iş parçacığı başlatıldı, model yükleniyor...")

        self.voice_timer = QTimer(self)
        self.voice_timer.setSingleShot(True)
        self.voice_timer.timeout.connect(self._request_voice_sample)
        self._schedule_next_voice_sample(delay=500)
        print("[VOICE] Sistem hazır olduğunda konuşmanız için sizi bilgilendireceğiz.")

    def _init_soil_monitoring(self):
        self.soil_timer = QTimer(self)
        self.soil_timer.timeout.connect(self._auto_check_soil)
        self.soil_timer.start(SOIL_CHECK_INTERVAL_MS)
        print(f"[SOIL] Otomatik toprak nem kontrolü başlatıldı ({SOIL_CHECK_INTERVAL_MS}ms aralıkla)")
        self.db.log("SOIL_AUTO_START", f"Otomatik kontrol: {SOIL_CHECK_INTERVAL_MS}ms")

    def _auto_check_soil(self):
        if self.pending_action:
            print("[SOIL] Bekleyen onay var, toprak kontrolü atlandı")
            return
        
        print("[SOIL] Otomatik toprak nem kontrolü yapılıyor...")
        self.check_soil_moisture()
        
    def _request_voice_sample(self):
        if not self.voice or self.voice_busy:
            print("[VOICE] Meşgul veya hazır değil, ses örneklemesi atlanıyor...")
            self._schedule_next_voice_sample(delay=2000)  
            return

        self.voice_busy = True
        print("[VOICE] Şimdi konuşabilirsiniz ({} sn)...".format(WHISPER_DURATION_SEC))
        QMetaObject.invokeMethod(
            self.voice,
            "ask_once",
            Qt.ConnectionType.QueuedConnection,
        )

    # =====================================================
    #  OK GESTURE CALLBACK
    # =====================================================
    def on_ok_detected(self):
        if not self.pending_action:
            return
            
        action = self.pending_action
        self.pending_action = None

        if action == "LAMP_OFF":
            gpio_control.light_off()
            message = "Lamba kapatıldı."
            self.info_label.setText(f"{message} (OK)")
            self._speak_status(message)
            self.db.log("LAMP_OFF", "Kullanıcı OK jestiyle kapattı")

        elif action == "TV_OFF":
            gpio_control.tv_off()
            message = "Televizyon kapatıldı."
            self.info_label.setText(f"{message} (OK)")
            self._speak_status(message)
            self.db.log("TV_OFF", "Kullanıcı OK jestiyle kapattı")
            
        elif action == "WATER_ON":
            gpio_control.water_on()
            message = "Sulama başlatıldı."
            self.info_label.setText(f"{message} (OK)")
            self._speak_status(message)
            self.db.log("WATER_ON", "Kullanıcı OK jestiyle başlattı")
            
        elif action == "WATER_OFF":
            gpio_control.water_off()
            message = "Sulama durduruldu."
            self.info_label.setText(f"{message} (OK)")
            self._speak_status(message)
            self.db.log("WATER_OFF", "Kullanıcı OK jestiyle durdurdu")
        
        self._resume_voice_sampling(delay=VOICE_POST_TTS_DELAY_MS)

    def on_cancel_gesture(self):
        if not self.pending_action:
            return

        self.db.log("GESTURE_CANCEL", "Açık el ile iptal edildi")
        self.pending_action = None
        self.info_label.setText("İşlem açık el hareketiyle iptal edildi.")
        
        self._resume_voice_sampling(delay=1000)

    # =====================================================
    #  VOICE CALLBACK (MAIN AI BRAIN)
    # =====================================================
    def on_voice_text(self, text):
        self.voice_busy = False

        if not text:
            print("[VOICE] Ses algılanamadı, 3 saniye sonra tekrar denenecek.")
            self._schedule_next_voice_sample(delay=3000)  
            return

        print(f"[VOICE] Algılanan metin: {text}")
        self.db.log("VOICE_INPUT", text)
        intent = parse_intent(text)

        if self.pending_action:
            if intent == "YES":
                self.on_ok_detected()
                return
            if intent == "NO":
                self.pending_action = None
                self.info_label.setText("İşlem iptal edildi.")
                self._schedule_next_voice_sample(delay=1000) 
                return

        # Normal komutlar
        if intent in ["LAMP_ON", "LAMP_OFF", "TV_ON", "TV_OFF", "WATER_ON", "WATER_OFF"]:
            self.execute_device_action(intent)
            self._schedule_next_voice_sample(delay=1000)  
            return
            
        if intent == "SOIL_MOISTURE":
            self.check_soil_moisture()
            self._schedule_next_voice_sample(delay=1000) 
            return

        self.info_label.setText("Komut anlaşılamadı.")
    # =====================================================
    #  DEVICE ACTION HANDLER
    # =====================================================
    def execute_device_action(self, intent):
        if intent == "LAMP_ON":
            gpio_control.light_on()
            self.db.log("LAMP_ON", "Sesli komutla açıldı")
            self.info_label.setText("Lamba açıldı.")
            self._speak_status("Lamba açıldı.")
            return

        if intent == "TV_ON":
            gpio_control.tv_on()
            self.db.log("TV_ON", "Sesli komutla açıldı")
            self.info_label.setText("TV açıldı.")
            self._speak_status("Televizyon açıldı.")
            return

        if intent == "WATER_ON":
            gpio_control.water_on()
            self.db.log("WATER_ON", "Sulama başlatıldı")
            self.info_label.setText("Sulama başlatıldı.")
            self._speak_status("Sulama başlatıldı.")
            return

        if intent == "LAMP_OFF":
            self.ask_user("Lambayı kapatmamı ister misiniz?", "LAMP_OFF")

        elif intent == "TV_OFF":
            self.ask_user("Televizyonu kapatmamı ister misiniz?", "TV_OFF")

        elif intent == "WATER_OFF":
            self.ask_user("Sulamayı durdurmamı ister misiniz?", "WATER_OFF")

    # =====================================================
    #  ASK USER (TTS + SCREEN)
    # =====================================================
    def ask_user(self, question, action, source="manual"):
        self.pending_action = action
        self.info_label.setText(question)
        self._suspend_voice_sampling()
        if TTS_ENABLED:
            speak(question)
        self.db.log("ASK", f"{source.upper()} -> {question}")

    def _schedule_next_voice_sample(self, delay=None):
        if not self.voice_timer:
            return
        interval = delay if delay is not None else VOICE_POLL_INTERVAL_MS
        self.voice_timer.start(interval)

    def _speak_status(self, message):
        if TTS_ENABLED:
            self._suspend_voice_sampling()
            speak(message)
            self._resume_voice_sampling(delay=VOICE_POST_TTS_DELAY_MS)
    def _suspend_voice_sampling(self):
        if self.voice_timer:
            self.voice_timer.stop()
        self.voice_busy = True

    def _resume_voice_sampling(self, delay=None):
        self.voice_busy = False
        self._schedule_next_voice_sample(delay=delay)

    def on_habit_trigger(self, action, question):
        if self.pending_action:
            return
        self.ask_user(question, action, source="habit")
        
    def check_soil_moisture(self):

        try:
            is_dry = gpio_control.read_soil_sensor()
            
            if is_dry:
               self.db.log("SOIL_CHECK", "Toprak kuru algılandı")
               self.ask_user("Toprak kuru. Sulamayı başlatmamı ister misiniz?", "WATER_ON", source="soil_sensor")
            else:
                message = "Toprak nemli. Sulama gerekmiyor."
                self.info_label.setText(f"?? {message}")
                self._speak_status(message)
                self.db.log("SOIL_CHECK", "Toprak nemli")
        
        except Exception as e:
            error_msg = f"Sensör okunamadı: {e}"
            self.info_label.setText(f"?? {error_msg}")
            self.db.log("SOIL_ERROR", str(e))
            print(f"[ERROR] {error_msg}")

    def closeEvent(self, event):
        print("[SYSTEM] Kapatma işlemi başlatılıyor...")
        
        if self.voice_timer:
            self.voice_timer.stop()
            self.voice_timer = None
            
        if self.soil_timer:
            print("[SYSTEM] Toprak nem timer'ı durduruluyor...")
            self.soil_timer.stop()
            self.soil_timer = None
        
        # 2. Voice thread'ini durdur
        if self.voice_thread and self.voice_thread.isRunning():
            print("[SYSTEM] Voice thread durduruluyor...")
            self.voice_thread.quit()
            if not self.voice_thread.wait(5000):
                print("[WARNING] Voice thread 5 saniyede durmadı, terminate ediliyor...")
                self.voice_thread.terminate()
                self.voice_thread.wait()
        
        if self.habit_reminder:
            print("[SYSTEM] Habit reminder durduruluyor...")
            self.habit_reminder.stop()
        
        print("[SYSTEM] Kamera durduruluyor...")
        self.camera.stop()
        
        # 5. GPIO temizle
        print("[SYSTEM] GPIO temizleniyor...")
        gpio_control.cleanup()
        
        print("[SYSTEM] Veritabanı kapatılıyor...")
        self.db.close()
        
        print("[SYSTEM] Kapatma tamamlandı.")
        super().closeEvent(event)
