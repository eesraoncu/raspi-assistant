from collections import Counter
from dataclasses import dataclass
from typing import Callable, Optional

from PyQt6.QtCore import QObject, QTimer, QTime, QDate, Qt

from config.settings import (
    HABIT_CHECK_INTERVAL_MS,
    HABIT_HISTORY_DAYS,
    HABIT_MIN_OCCURRENCES,
    HABIT_BIN_SIZE_MIN,
    HABIT_TIME_TOLERANCE_MIN,
)


@dataclass
class HabitRule:
    event_type: str
    action: str
    question: str


class HabitReminder(QObject):

    def __init__(self, db, trigger_callback: Callable[[str, str], None], parent=None):
        super().__init__(parent)
        self.db = db
        self.trigger_callback = trigger_callback

        self.rules = [
            HabitRule(
                event_type="LAMP_OFF",
                action="LAMP_OFF",
                question="Her zamanki gibi lambayı kapatayım mı?",
            ),
            HabitRule(
                event_type="TV_OFF",
                action="TV_OFF",
                question="Saat geldi, televizyonu kapatmamı ister misiniz?",
            ),
            HabitRule(
                event_type="WATER_OFF",
                action="WATER_OFF",
                question="Sulamayı kapatmamı ister misiniz?",
            ),
        ]

        self.sent_today = {}

        self.timer = QTimer(self)
        self.timer.setInterval(HABIT_CHECK_INTERVAL_MS)
        self.timer.timeout.connect(self.check_habits)
        self.timer.start()

    def stop(self):
        self.timer.stop()

    def check_habits(self):
        current_minutes = self._current_minutes()
        today = QDate.currentDate().toString(Qt.DateFormat.ISODate)

        for rule in self.rules:
            if self.sent_today.get(rule.event_type) == today:
                continue

            target = self._detect_target_minute(rule.event_type)
            if target is None:
                continue

            if abs(current_minutes - target) <= HABIT_TIME_TOLERANCE_MIN:
                self.sent_today[rule.event_type] = today
                self.db.log(
                    "HABIT_TRIGGER",
                    f"{rule.action} Önerildi ~{target} dk",
                )
                self.trigger_callback(rule.action, rule.question)

    def _detect_target_minute(self, event_type: str) -> Optional[int]:
        minutes = self.db.get_event_minutes(
            event_type,
            days=HABIT_HISTORY_DAYS,
        )
        if not minutes:
            return None

        bins = [m // HABIT_BIN_SIZE_MIN for m in minutes]
        histogram = Counter(bins)
        if not histogram:
            return None

        best_bin, count = histogram.most_common(1)[0]
        if count < HABIT_MIN_OCCURRENCES:
            return None

        bin_values = [m for m in minutes if m // HABIT_BIN_SIZE_MIN == best_bin]
        if not bin_values:
            return None

        return sum(bin_values) // len(bin_values)

    @staticmethod
    def _current_minutes() -> int:
        now = QTime.currentTime()
        return now.hour() * 60 + now.minute()

