import math
from typing import Optional, Tuple

import cv2
import numpy as np

try:
    import mediapipe as mp  
except (ImportError, OSError): 
    mp = None


class HandDetector:
    def __init__(self):
        self._mp_hands = None
        self._mp_draw = None
        self._connections = None
        self._mediapipe_enabled = False
        self._face_cascade = None
        try:
            cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
            cascade = cv2.CascadeClassifier(cascade_path)
            if not cascade.empty():
                self._face_cascade = cascade
        except Exception:
            self._face_cascade = None

        if mp is not None:
            try:
                self._mp_hands = mp.solutions.hands.Hands(
                    static_image_mode=False,
                    max_num_hands=1,
                    min_detection_confidence=0.55,
                    min_tracking_confidence=0.5,
                    model_complexity=0,
                )
                self._mp_draw = mp.solutions.drawing_utils
                self._connections = mp.solutions.hands.HAND_CONNECTIONS
                self._mediapipe_enabled = True
            except Exception:
                self._mp_hands = None
                self._mp_draw = None
                self._connections = None
                self._mediapipe_enabled = False

        self._skin_lower = np.array([0, 30, 60], dtype=np.uint8)
        self._skin_upper = np.array([25, 180, 255], dtype=np.uint8)
        self._min_skin_ratio = 0.18
        self._min_finger_ratio = 0.35
        self._min_contour_area = 2500
        self._defect_depth_thresh = 9000
        self._defect_angle_thresh = math.radians(75)
        self._lightweight_mode = not self._mediapipe_enabled

    def analyze(self, frame) -> Tuple[Optional[str], any]:
        if self._mediapipe_enabled:
            return self._analyze_with_mediapipe(frame)
        return self._analyze_with_cv(frame)

    def _analyze_with_mediapipe(self, frame) -> Tuple[Optional[str], any]:
        denoised = self._preprocess_frame(frame)
        rgb = cv2.cvtColor(denoised, cv2.COLOR_BGR2RGB)
        result = self._mp_hands.process(rgb)

        gesture = None
        if result.multi_hand_landmarks:
            for hand_landmarks, handedness in zip(
                result.multi_hand_landmarks, result.multi_handedness
            ):
                coords = [(lm.x, lm.y, lm.z) for lm in hand_landmarks.landmark]
                finger_ratio = self._finger_presence_ratio(coords)
                if finger_ratio < self._min_finger_ratio:
                    continue

                bbox = self._landmark_bbox(hand_landmarks, frame.shape)
                skin_ratio = self._skin_confidence(frame, bbox)
                if skin_ratio < self._min_skin_ratio:
                    continue

                label = handedness.classification[0].label
                gesture = self._classify(coords, label)
                if gesture:
                    self._mp_draw.draw_landmarks(frame, hand_landmarks, self._connections)
                    break

        return gesture, frame

    def _analyze_with_cv(self, frame) -> Tuple[Optional[str], any]:
        denoised = self._preprocess_frame(frame)
        faces = self._detect_faces(denoised)
        mask = self._skin_mask(denoised, faces)
        contour, idx, contours, hierarchy = self._largest_hand_contour(mask)
        if contour is None or idx == -1:
            return None, frame

        hull = cv2.convexHull(contour, returnPoints=False)
        if hull is None or len(hull) < 3:
            return None, frame

        defects = cv2.convexityDefects(contour, hull)
        finger_count = self._count_fingers_from_defects(contour, defects)

        ok_detected = self._detect_ok_loop(idx, contours, hierarchy)
        gesture = None
        if ok_detected and finger_count <= 2:
            gesture = "OK"
        elif not ok_detected and finger_count >= 4:
            gesture = "OPEN"

        if gesture:
            cv2.drawContours(frame, [contour], -1, (0, 255, 0), 2)
            hull_pts = cv2.convexHull(contour)
            cv2.polylines(frame, [hull_pts], True, (255, 0, 0), 1)

        return gesture, frame
    @staticmethod
    def _classify(coords, handed_label: str) -> Optional[str]:
        def is_finger_extended(tip_idx, pip_idx):
            return coords[tip_idx][1] < coords[pip_idx][1]

        extended_fingers = sum(
            is_finger_extended(tip, pip)
            for tip, pip in zip([8, 12, 16, 20], [6, 10, 14, 18])
        )

        thumb_tip = coords[4]
        thumb_ip = coords[3]
        thumb_extended = (
            thumb_tip[0] > thumb_ip[0]
            if handed_label == "Right"
            else thumb_tip[0] < thumb_ip[0]
        )

        index_tip = coords[8]
        dist_thumb_index = math.dist(
            (thumb_tip[0], thumb_tip[1]), (index_tip[0], index_tip[1])
        )

        if dist_thumb_index < 0.08 and extended_fingers <= 2:
            return "OK"

        if thumb_extended and extended_fingers >= 3:
            return "OPEN"

        return None

    def _preprocess_frame(self, frame):
        if self._lightweight_mode:
            # Fast path optimized for Raspberry Pi: single blur + slight denoise
            blurred = cv2.GaussianBlur(frame, (3, 3), 0)
            return cv2.medianBlur(blurred, 3)

        denoised = cv2.bilateralFilter(frame, d=5, sigmaColor=60, sigmaSpace=60)
        denoised = cv2.GaussianBlur(denoised, (3, 3), 0)

        ycrcb = cv2.cvtColor(denoised, cv2.COLOR_BGR2YCrCb)
        y, cr, cb = cv2.split(ycrcb)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        y = clahe.apply(y)
        ycrcb = cv2.merge((y, cr, cb))

        return cv2.cvtColor(ycrcb, cv2.COLOR_YCrCb2BGR)

    def _landmark_bbox(self, hand_landmarks, shape, padding: int = 12):
        h, w, _ = shape
        xs = [lm.x * w for lm in hand_landmarks.landmark]
        ys = [lm.y * h for lm in hand_landmarks.landmark]

        min_x = max(int(min(xs)) - padding, 0)
        max_x = min(int(max(xs)) + padding, w - 1)
        min_y = max(int(min(ys)) - padding, 0)
        max_y = min(int(max(ys)) + padding, h - 1)

        return min_x, min_y, max_x, max_y
    def _skin_confidence(self, frame, bbox):
        x1, y1, x2, y2 = bbox
        roi = frame[y1:y2, x1:x2]
        if roi.size == 0:
            return 0.0

        hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
        mask = cv2.inRange(hsv, self._skin_lower, self._skin_upper)
        mask = cv2.medianBlur(mask, 5)
        non_zero = cv2.countNonZero(mask)
        total = mask.shape[0] * mask.shape[1]

        return non_zero / max(total, 1)

    @staticmethod
    def _finger_presence_ratio(coords):
        def is_finger_extended(tip_idx, pip_idx):
            return coords[tip_idx][1] < coords[pip_idx][1]

        states = [
            is_finger_extended(tip, pip)
            for tip, pip in zip([8, 12, 16, 20], [6, 10, 14, 18])
        ]
        return sum(states) / len(states)

    def _skin_mask(self, frame, faces=None):
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        mask = cv2.inRange(hsv, self._skin_lower, self._skin_upper)
        mask = cv2.GaussianBlur(mask, (5, 5), 0)
        mask = cv2.erode(mask, np.ones((3, 3), np.uint8), iterations=1)
        mask = cv2.dilate(mask, np.ones((5, 5), np.uint8), iterations=2)
        if faces is not None and len(faces) > 0:
            mask = self._suppress_faces_in_mask(mask, faces)
        return mask

    def _detect_faces(self, frame):
        if self._face_cascade is None:
            return []

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self._face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=4,
            minSize=(80, 80),
        )
        return faces

    @staticmethod
    def _suppress_faces_in_mask(mask, faces):
        h, w = mask.shape[:2]
        for (x, y, fw, fh) in faces:
            pad_w = int(fw * 0.12)
            pad_h = int(fh * 0.18)
            x1 = max(x - pad_w, 0)
            y1 = max(y - pad_h, 0)
            x2 = min(x + fw + pad_w, w)
            y2 = min(y + fh + pad_h, h)
            mask[y1:y2, x1:x2] = 0
        return mask

    def _largest_hand_contour(self, mask):
        contours, hierarchy = cv2.findContours(
            mask, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE
        )
        if not contours:
            return None, -1, None, None

        areas = [cv2.contourArea(cnt) for cnt in contours]
        idx = int(np.argmax(areas))
        if areas[idx] < self._min_contour_area:
            return None, -1, None, None

        return contours[idx], idx, contours, hierarchy

    def _count_fingers_from_defects(self, contour, defects):
        if defects is None:
            return 0

        count = 0
        for defect in defects:
            s, e, f, depth = defect[0]
            start = contour[s][0]
            end = contour[e][0]
            far = contour[f][0]

            a = np.linalg.norm(end - start)
            b = np.linalg.norm(far - start)
            c = np.linalg.norm(end - far)

            if b == 0 or c == 0:
                continue

            cos_angle = (b**2 + c**2 - a**2) / (2 * b * c + 1e-6)
            cos_angle = max(-1.0, min(1.0, cos_angle))
            angle = math.acos(cos_angle)
            if angle < self._defect_angle_thresh and depth > self._defect_depth_thresh:
                count += 1

        return min(count + 1, 5)

    def _detect_ok_loop(self, contour_idx, contours, hierarchy):
        if hierarchy is None or contour_idx < 0:
            return False

        hierarchy = hierarchy[0]
        child = hierarchy[contour_idx][2]
        while child != -1:
            hole_area = cv2.contourArea(contours[child])
            if hole_area > 200 and self._is_contour_circular(contours[child]):
                return True
            child = hierarchy[child][0]

        return False

    @staticmethod
    def _is_contour_circular(contour):
        perimeter = cv2.arcLength(contour, True)
        area = cv2.contourArea(contour)
        if perimeter == 0:
            return False

        circularity = 4 * math.pi * area / (perimeter**2 + 1e-6)
        return 0.45 < circularity < 1.25
