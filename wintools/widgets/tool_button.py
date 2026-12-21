"""Nút chức năng tùy biến với icon màu, chữ gạch chân phím tắt và viền focus."""

from __future__ import annotations

import html
from typing import Tuple

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QSizePolicy

from wintools.config import ToolItem
from wintools.icons import get_pixmap
from wintools.themes import ThemePalette


def parse_mnemonic_label(raw_label: str) -> Tuple[str, str, str]:
    """Tách ký tự sau '&' để tạo plain text, RichText gạch chân và ký tự phím tắt."""
    amp_idx = raw_label.find("&")
    if amp_idx == -1 or amp_idx == len(raw_label) - 1:
        escaped = html.escape(raw_label)
        return raw_label, escaped, ""

    before = raw_label[:amp_idx]
    target = raw_label[amp_idx + 1]
    after = raw_label[amp_idx + 2 :]
    plain = before + target + after
    rich = f"{html.escape(before)}<u>{html.escape(target)}</u>{html.escape(after)}"
    return plain, rich, target


class ToolButton(QPushButton):
    """Nút bo tròn giống bố cục tham chiếu: icon trái + chữ căn giữa có gạch chân."""

    def __init__(self, item: ToolItem, parent=None) -> None:
        super().__init__(parent)
        self.item = item
        plain_text, rich_text, mnemonic = parse_mnemonic_label(item.label)
        self.mnemonic_char = mnemonic

        self.setObjectName("ToolButton")
        self.setProperty("active", "true" if item.default_focused else "false")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(35)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setAccessibleName(plain_text)
        self.setToolTip(item.description)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 0, 10, 0)
        layout.setSpacing(7)
        layout.addStretch(1)

        self._icon_label = QLabel(self)
        self._icon_label.setFixedSize(16, 16)
        self._icon_label.setScaledContents(False)
        self._icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._icon_label.setPixmap(get_pixmap(item.icon, size=16))
        self._icon_label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self._icon_label.setStyleSheet("background: transparent; border: none;")

        self._text_label = QLabel(rich_text, self)
        self._text_label.setTextFormat(Qt.TextFormat.RichText)
        self._text_label.setAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
        self._text_label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        font = QFont("Segoe UI", 9)
        font.setPixelSize(13)
        self._text_label.setFont(font)

        layout.addWidget(self._icon_label)
        layout.addWidget(self._text_label)
        layout.addStretch(1)

    def set_active(self, active: bool) -> None:
        self.setProperty("active", "true" if active else "false")
        self.style().unpolish(self)
        self.style().polish(self)
        self.update()

    def apply_theme(self, theme: ThemePalette) -> None:
        self.setStyleSheet(
            f"""
            QPushButton#ToolButton {{
                background-color: {theme.btn_bg};
                border: 1px solid {theme.btn_border};
                border-radius: 7px;
                padding: 0px;
            }}
            QPushButton#ToolButton:hover {{
                background-color: {theme.btn_bg_hover};
                border: 1px solid {theme.btn_border_hover};
            }}
            QPushButton#ToolButton:pressed {{
                background-color: {theme.btn_bg_pressed};
            }}
            QPushButton#ToolButton[active="true"],
            QPushButton#ToolButton:focus {{
                background-color: {theme.btn_focus_bg};
                border: 1.5px solid {theme.btn_focus_border};
            }}
            """
        )
        self._text_label.setStyleSheet(
            f"background: transparent; border: none; color: {theme.btn_text};"
        )
