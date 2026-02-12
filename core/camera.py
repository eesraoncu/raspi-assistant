import cv2
import time
from PyQt6.QtCore import QTimer, Qt
from PyQt6.QtGui import QImage, QPixmap

from core.hand_detector import HandDetector


class Camera:
    def __init__(
        self,
        label_widget,
        on_ok_callback=None,
        on_cancel_callback=None,
    ):
        self.label = label_widget
        self.on_ok_callback = on_ok_callback
        self.on_cancel_callback = on_cancel_callback
        self.cap = None
        self.timer = QTimer()
        self.detector = HandDetector()

        self.last_ok_time = 0
        self.ok_cooldown = 1.5
        self.last_cancel_time = 0
        self.cancel_cooldown = 1.5
        self.cancel_block_until = 0
        
        self.active_gesture = None
        self.gesture_start_time = 0.0
        self.gesture_hold_thresholds = {"OK": 0.25, "OPEN": 0.45}

    def start(self):
        self.cap = cv2.VideoCapture(0)
        self.timer.timeout.connect(self.update_frame)
        self.timer.start(35)

    def update_frame(self):
        ret, frame = self.cap.read()
        if not ret:
            return

        frame = cv2.flip(frame, 1)
        h, w, _ = frame.shape

        gesture, frame = self.detector.analyze(frame)
        now = time.time()
        
        confirmed_gesture = self._confirm_gesture_stability(gesture, now)

        if (
            confirmed_gesture == "OK"
            and (now - self.last_ok_time) > self.ok_cooldown
            and now > self.cancel_block_until
        ):
            self.last_ok_time = now
            if self.on_ok_callback:
                self.on_ok_callback()

        if (
            confirmed_gesture == "OPEN"
            and (now - self.last_cancel_time) > self.cancel_cooldown
        ):
            self.last_cancel_time = now
            self.cancel_block_until = now + 1.5
            if self.on_cancel_callback:
                self.on_cancel_callback()

        # ---------- FRAME TO QT ----------
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = QImage(rgb.data, w, h, 3*w, QImage.Format.Format_RGB888)
        pix = QPixmap.fromImage(img).scaled(
            640, 480, Qt.AspectRatioMode.KeepAspectRatio
        )
        self.label.setPixmap(pix)
        
            
    def _confirm_gesture_stability(self, gesture, timestamp):
        if not gesture:
            self.active_gesture = None
            self.gesture_start_time = 0.0
            return None

        if gesture != self.active_gesture:
            self.active_gesture = gesture
            self.gesture_start_time = timestamp
            return None

        hold_time = timestamp - self.gesture_start_time
        threshold = self.gesture_hold_thresholds.get(gesture, 0.0)
        if hold_time >= threshold:
            self.active_gesture = None
            self.gesture_start_time = 0.0
            return gesture

        return None

    def stop(self):
        self.timer.stop()
        if self.cap:
            self.cap.release()
