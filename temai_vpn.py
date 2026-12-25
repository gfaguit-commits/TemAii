import ctypes
import json
import os
import random
import subprocess
import sys
import time
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor, QLinearGradient, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QStackedWidget,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

SERVERS = [
    {
        "id": "de-1",
        "name": "Frankfurt #1",
        "country": "Германия",
        "proto": "VLESS",
        "tag": "VLESS + Reality",
        "ping": 38,
        "host": "de1.temai.example",
        "port": 443,
    },
    {
        "id": "nl-1",
        "name": "Amsterdam #2",
        "country": "Нидерланды",
        "proto": "WireGuard",
        "tag": "WireGuard Amnezia",
        "ping": 44,
        "host": "nl2.temai.example",
        "port": 51820,
    },
    {
        "id": "fi-1",
        "name": "Helsinki #1",
        "country": "Финляндия",
        "proto": "Hysteria2",
        "tag": "Hysteria2 QUIC",
        "ping": 29,
        "host": "fi1.temai.example",
        "port": 8443,
    },
    {
        "id": "sg-1",
        "name": "Singapore #1",
        "country": "Сингапур",
        "proto": "Shadowsocks",
        "tag": "Shadowsocks 2022",
        "ping": 162,
        "host": "sg1.temai.example",
        "port": 8388,
    },
]


def base_dir() -> str:
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def build_config(srv: dict, route_mode: str = "rule") -> dict:
    return {
        "log": {"level": "info"},
        "route": {"final": "proxy" if route_mode == "global" else "rule"},
        "inbounds": [{"type": "mixed", "listen": "127.0.0.1", "listen_port": 10808}],
        "outbounds": [
            {
                "type": srv["proto"].lower(),
                "tag": "proxy",
                "server": srv["host"],
                "server_port": srv["port"],
            }
        ],
    }


class PowerButton(QPushButton):
    def __init__(self, parent=None):
        super().__init__("ПОДКЛЮЧИТЬ", parent)
        self.connected = False
        self.accent = QColor("#22d3ee")
        self.setFixedSize(168, 168)
        self.setCursor(Qt.PointingHandCursor)

    def set_state(self, connected: bool, accent_hex: str):
        self.connected = connected
        self.accent = QColor("#22c55e" if connected else accent_hex)
        self.setText("ОТКЛЮЧИТЬ" if connected else "ПОДКЛЮЧИТЬ")
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = self.rect().adjusted(12, 12, -12, -12)

        glow = QColor(self.accent)
        glow.setAlpha(48 if not self.connected else 80)
        p.setPen(QPen(glow, 10))
        p.setBrush(Qt.NoBrush)
        p.drawEllipse(r)

        grad = QLinearGradient(r.topLeft(), r.bottomRight())
        grad.setColorAt(0.0, QColor("#182b3f") if not self.connected else QColor("#143826"))
        grad.setColorAt(1.0, QColor("#0d131f"))
        p.setPen(QPen(self.accent, 3))
        p.setBrush(grad)
        p.drawEllipse(r)

        p.setPen(QColor("#eef2f7"))
        font = self.font()
        font.setBold(True)
        font.setPointSize(11)
        p.setFont(font)
        p.drawText(self.rect(), Qt.AlignCenter, self.text())


class SpeedChart(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.history = [0.0] * 36
        self.accent = QColor("#22d3ee")
        self.setMinimumHeight(150)
        self.setAttribute(Qt.WA_TranslucentBackground)

    def push(self, value: float, accent_hex: str):
        self.accent = QColor(accent_hex)
        prev = self.history[-1]
        smoothed = prev * 0.45 + max(0.0, min(20.0, value)) * 0.55
        self.history.append(smoothed)
        self.history.pop(0)
        self.update()

    def reset_flat(self, accent_hex: str):
        self.accent = QColor(accent_hex)
        self.history = [0.0] * 36
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = float(self.width()), float(self.height())

        p.setPen(QPen(QColor(255, 255, 255, 16), 1))
        for i in range(1, 4):
            y = h * i / 4.0
            p.drawLine(0, y, w, y)

        if
