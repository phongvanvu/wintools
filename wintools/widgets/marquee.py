"""Thanh chữ chạy mượt ở chân cửa sổ."""

from __future__ import annotations

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor, QFont, QFontMetrics, QPainter
from PySide6.QtWidgets import QWidget

from wintools.themes import DARK_THEME, ThemePalette


class MarqueeLabel(QWidget):
    """Hiển thị thông báo chạy ngang liên tục, tạm dừng khi rê chuột vào."""

    def __init__(self, text: str, parent=None) -> None:
        super().__init__(parent)
        self._text = text
        self._theme: ThemePalette = DARK_THEME
        self._offset = 0
        self._gap = 64
        self._paused = False

        font = QFont("Segoe UI", 9)
        font.setPixelSize(12)
        self._font = font
        self.setFixedHeight(22)

        self._timer = QTimer(self)
        self._timer.setInterval(25)
        self._timer.timeout.connect(self._advance)
        self._timer.start()

    def set_text(self, text: str) -> None:
        self._text = text
        self._offset = 0
        self.update()

    def apply_theme(self, theme: ThemePalette) -> None:
        self._theme = theme
        self.update()

    def enterEvent(self, event) -> None:
        self._paused = True
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:
        self._paused = False
        super().leaveEvent(event)

    def _advance(self) -> None:
        if self._paused or not self._text:
            return
        fm = QFontMetrics(self._font)
        cycle = fm.horizontalAdvance(self._text) + self._gap
        if cycle <= 0:
            return
        self._offset = (self._offset + 1) % cycle
        self.update()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
        painter.setFont(self._font)
        painter.setPen(QColor(self._theme.footer_text))

        fm = QFontMetrics(self._font)
        text_width = fm.horizontalAdvance(self._text)
        cycle = text_width + self._gap
        y = (self.height() + fm.ascent() - fm.descent()) // 2

        x = -self._offset
        while x < self.width():
            painter.drawText(x, y, self._text)
            x += cycle
        painter.end()
