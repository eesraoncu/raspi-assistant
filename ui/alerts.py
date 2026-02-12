from PyQt6.QtWidgets import QDialog, QLabel, QPushButton, QVBoxLayout, QHBoxLayout
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont


class InfoPopup(QDialog):
    def __init__(self, message: str):
        super().__init__()
        self.setWindowTitle("Bilgi")
        self.setStyleSheet("background-color: #2e2e2e;")

        label = QLabel(message)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setStyleSheet("color: white;")
        label.setFont(QFont("Arial", 14))

        ok_btn = QPushButton("Tamam")
        ok_btn.clicked.connect(self.accept)

        layout = QVBoxLayout()
        layout.addWidget(label)
        layout.addWidget(ok_btn)

        self.setLayout(layout)
        self.resize(300, 150)


class ConfirmPopup(QDialog):
    def __init__(self, question: str):
        super().__init__()
        self.setWindowTitle("Onay Istegi")
        self.setStyleSheet("background-color: #2e2e2e;")

        label = QLabel(question)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setStyleSheet("color: yellow;")
        label.setFont(QFont("Arial", 16))

        yes_btn = QPushButton("Evet")
        no_btn = QPushButton("Hayır")

        yes_btn.clicked.connect(lambda: self.done(1))
        no_btn.clicked.connect(lambda: self.done(0))

        btn_layout = QHBoxLayout()
        btn_layout.addWidget(yes_btn)
        btn_layout.addWidget(no_btn)

        main_layout = QVBoxLayout()
        main_layout.addWidget(label)
        main_layout.addLayout(btn_layout)

        self.setLayout(main_layout)
        self.resize(350, 180)


class LargeAlert(QDialog):
    def __init__(self, text: str):
        super().__init__()
        self.setWindowTitle("Uyarı")
        self.setStyleSheet("background-color: black;")

        label = QLabel(text)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setStyleSheet("color: #00ff00;")
        label.setFont(QFont("Arial", 32, QFont.Weight.Bold))

        layout = QVBoxLayout()
        layout.addWidget(label)
        self.setLayout(layout)
        self.showFullScreen()
