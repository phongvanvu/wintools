"""Hộp thoại hiển thị thông tin module sẵn sàng tích hợp cho từng nút chức năng."""

from __future__ import annotations

import platform
import sys

import PySide6
import psutil
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
)

from wintools import __version__
from wintools.config import ToolItem
from wintools.icons import get_pixmap
from wintools.themes import ThemePalette, build_dialog_stylesheet
from wintools.widgets.tool_button import parse_mnemonic_label


class ToolDialog(QDialog):
    """Hộp thoại xem chi tiết chức năng và trạng thái tích hợp của từng nút."""

    def __init__(self, item: ToolItem, theme: ThemePalette, parent=None) -> None:
        super().__init__(parent)
        plain_title, _, _ = parse_mnemonic_label(item.label)
        self.setWindowTitle(plain_title)
        self.setModal(True)
        self.setMinimumWidth(460)
        self.setStyleSheet(build_dialog_stylesheet(theme))

        root = QVBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(12)

        card = QFrame(self)
        card.setObjectName("DialogCard")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(16, 16, 16, 16)
        card_layout.setSpacing(10)

        header = QHBoxLayout()
        header.setSpacing(10)

        icon_lbl = QLabel(card)
        icon_lbl.setFixedSize(28, 28)
        icon_lbl.setPixmap(get_pixmap(item.icon, size=24))
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title_lbl = QLabel(plain_title, card)
        title_lbl.setObjectName("DialogTitle")

        badge_text = "Yêu cầu Admin" if item.requires_admin else "Chuẩn User"
        badge_bg = "#78350f" if item.requires_admin else "#1e3a5f"
        badge_fg = "#fde68a" if item.requires_admin else "#bae6fd"
        badge_lbl = QLabel(badge_text, card)
        badge_lbl.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        badge_lbl.setStyleSheet(
            f"background-color: {badge_bg}; color: {badge_fg}; "
            "border-radius: 6px; padding: 4px 10px; font-size: 11px; font-weight: 600;"
        )

        header.addWidget(icon_lbl)
        header.addWidget(title_lbl, 1)
        header.addWidget(badge_lbl, 0, Qt.AlignmentFlag.AlignVCenter)
        card_layout.addLayout(header)

        desc_lbl = QLabel(item.description, card)
        desc_lbl.setWordWrap(True)
        desc_lbl.setStyleSheet(f"color: {theme.btn_text}; font-size: 12.5px;")
        card_layout.addWidget(desc_lbl)

        if item.handler == "about":
            env_info = (
                f"• Phiên bản WinTools: v{__version__}\n"
                f"• Python: {sys.version.split()[0]} ({platform.architecture()[0]})\n"
                f"• PySide6: {PySide6.__version__} | psutil: {psutil.__version__}\n"
                f"• Giao diện hiện tại: {'Tối (Dark)' if theme.name == 'dark' else 'Sáng (Light)'}"
            )
            env_lbl = QLabel(env_info, card)
            env_lbl.setObjectName("DialogMuted")
            env_lbl.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            card_layout.addWidget(env_lbl)
        else:
            section_lbl = QLabel("Các tác vụ dự kiến tích hợp:", card)
            section_lbl.setStyleSheet(
                f"color: {theme.card_title_color}; font-weight: 600; font-size: 12px; margin-top: 4px;"
            )
            card_layout.addWidget(section_lbl)

            bullets = "\n".join(f"• {step}" for step in item.planned_actions)
            steps_lbl = QLabel(bullets, card)
            steps_lbl.setWordWrap(True)
            steps_lbl.setObjectName("DialogMuted")
            card_layout.addWidget(steps_lbl)

            note_lbl = QLabel(
                "Trạng thái: Đã dựng xong bộ khung UI. Có thể gắn logic xử lý ở bước tiếp theo.",
                card,
            )
            note_lbl.setWordWrap(True)
            note_lbl.setStyleSheet(
                f"color: {theme.subtitle_color}; font-size: 11.5px; margin-top: 4px;"
            )
            card_layout.addWidget(note_lbl)

        root.addWidget(card)

        btn_row = QHBoxLayout()
        btn_row.addStretch(1)
        close_btn = QPushButton("Đóng", self)
        close_btn.setObjectName("DialogPrimaryBtn")
        close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        close_btn.clicked.connect(self.accept)
        btn_row.addWidget(close_btn)
        root.addLayout(btn_row)
