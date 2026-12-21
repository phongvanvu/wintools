"""Thanh tiêu đề tùy biến cho cửa sổ không viền: kéo cửa sổ, đổi Dark/Light, thu nhỏ, đóng."""

from __future__ import annotations

from PySide6.QtCore import QPoint, Qt, Signal
from PySide6.QtGui import QFont, QMouseEvent
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from wintools.config import APP_SUBTITLE, APP_TITLE
from wintools.icons import get_icon, get_pixmap
from wintools.themes import DARK_THEME, ThemePalette


class TitleBar(QWidget):
    """Header với tiêu đề vàng, dòng nhắc bản quyền xanh và 3 nút điều khiển góc phải."""

    theme_toggled = Signal()
    minimize_requested = Signal()
    close_requested = Signal()

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._drag_offset: QPoint | None = None
        self._theme: ThemePalette = DARK_THEME

        root = QHBoxLayout(self)
        root.setContentsMargins(6, 4, 4, 2)
        root.setSpacing(6)

        # Spacer trái bằng chiều rộng cụm nút bên phải để tiêu đề căn giữa tuyệt đối
        left_balancer = QWidget(self)
        left_balancer.setFixedWidth(96)

        center_col = QVBoxLayout()
        center_col.setContentsMargins(0, 2, 0, 0)
        center_col.setSpacing(2)

        title_row = QHBoxLayout()
        title_row.setContentsMargins(0, 0, 0, 0)
        title_row.setSpacing(7)
        title_row.addStretch(1)

        self._gear_icon = QLabel(self)
        self._gear_icon.setFixedSize(18, 18)
        self._gear_icon.setPixmap(get_pixmap("app_gear", size=18))
        self._gear_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self._title_label = QLabel(APP_TITLE, self)
        title_font = QFont("Segoe UI", 11)
        title_font.setPixelSize(14)
        title_font.setWeight(QFont.Weight.Bold)
        self._title_label.setFont(title_font)

        title_row.addWidget(self._gear_icon)
        title_row.addWidget(self._title_label)
        title_row.addStretch(1)

        self._subtitle_label = QLabel(APP_SUBTITLE, self)
        self._subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sub_font = QFont("Segoe UI", 9)
        sub_font.setPixelSize(12)
        sub_font.setWeight(QFont.Weight.Medium)
        self._subtitle_label.setFont(sub_font)

        center_col.addLayout(title_row)
        center_col.addWidget(self._subtitle_label)

        # Cụm nút góc trên bên phải
        controls_wrap = QWidget(self)
        controls_wrap.setFixedWidth(96)
        controls_outer = QVBoxLayout(controls_wrap)
        controls_outer.setContentsMargins(0, 0, 0, 0)
        controls_outer.setSpacing(0)

        controls_row = QHBoxLayout()
        controls_row.setContentsMargins(0, 0, 0, 0)
        controls_row.setSpacing(5)
        controls_row.addStretch(1)

        self._theme_btn = QPushButton(self)
        self._theme_btn.setObjectName("TitleThemeBtn")
        self._theme_btn.setFixedSize(28, 21)
        self._theme_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._theme_btn.setIconSize(self._theme_btn.size() * 0.68)
        self._theme_btn.clicked.connect(self.theme_toggled.emit)

        self._min_btn = QPushButton("—", self)
        self._min_btn.setObjectName("TitleMinBtn")
        self._min_btn.setFixedSize(28, 21)
        self._min_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._min_btn.setToolTip("Thu nhỏ")
        self._min_btn.clicked.connect(self.minimize_requested.emit)

        self._close_btn = QPushButton("×", self)
        self._close_btn.setObjectName("TitleCloseBtn")
        self._close_btn.setFixedSize(28, 21)
        self._close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._close_btn.setToolTip("Đóng ứng dụng")
        self._close_btn.clicked.connect(self.close_requested.emit)

        controls_row.addWidget(self._theme_btn)
        controls_row.addWidget(self._min_btn)
        controls_row.addWidget(self._close_btn)

        controls_outer.addLayout(controls_row)
        controls_outer.addStretch(1)

        root.addWidget(left_balancer)
        root.addLayout(center_col, 1)
        root.addWidget(controls_wrap)

    def apply_theme(self, theme: ThemePalette) -> None:
        self._theme = theme
        self._title_label.setStyleSheet(
            f"background: transparent; color: {theme.title_color};"
        )
        self._subtitle_label.setStyleSheet(
            f"background: transparent; color: {theme.subtitle_color};"
        )

        if theme.name == "dark":
            self._theme_btn.setIcon(get_icon("moon_star", size=14))
            self._theme_btn.setToolTip("Chuyển sang giao diện Sáng")
        else:
            self._theme_btn.setIcon(get_icon("sun", size=14))
            self._theme_btn.setToolTip("Chuyển sang giao diện Tối")

        self._theme_btn.setStyleSheet(
            f"""
            QPushButton#TitleThemeBtn {{
                background-color: {theme.toggle_bg};
                border: 1px solid {theme.toggle_border};
                border-radius: 7px;
            }}
            QPushButton#TitleThemeBtn:hover {{
                background-color: {theme.toggle_bg_hover};
            }}
            """
        )
        self._min_btn.setStyleSheet(
            """
            QPushButton#TitleMinBtn {
                background-color: #2f80ed;
                color: #ffffff;
                border: none;
                border-radius: 7px;
                font-size: 11px;
                font-weight: 700;
                padding-bottom: 1px;
            }
            QPushButton#TitleMinBtn:hover {
                background-color: #3b8ef5;
            }
            QPushButton#TitleMinBtn:pressed {
                background-color: #2563eb;
            }
            """
        )
        self._close_btn.setStyleSheet(
            """
            QPushButton#TitleCloseBtn {
                background-color: #dc2626;
                color: #ffffff;
                border: none;
                border-radius: 7px;
                font-size: 14px;
                font-weight: 700;
                padding-bottom: 2px;
            }
            QPushButton#TitleCloseBtn:hover {
                background-color: #ef4444;
            }
            QPushButton#TitleCloseBtn:pressed {
                background-color: #b91c1c;
            }
            """
        )

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            win = self.window()
            handle = win.windowHandle()
            if handle is not None and handle.startSystemMove():
                event.accept()
                return
            self._drag_offset = event.globalPosition().toPoint() - win.frameGeometry().topLeft()
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if self._drag_offset is not None and (event.buttons() & Qt.MouseButton.LeftButton):
            self.window().move(event.globalPosition().toPoint() - self._drag_offset)
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        self._drag_offset = None
        super().mouseReleaseEvent(event)
