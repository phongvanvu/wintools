"""Thẻ nhóm chức năng với viền nét đứt bo góc và tiêu đề nổi góc trên trái."""

from __future__ import annotations

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPainterPath, QPen, QRegion
from PySide6.QtWidgets import QGridLayout, QHBoxLayout, QLabel, QSizePolicy, QWidget

from wintools.config import ToolGroup
from wintools.icons import get_pixmap
from wintools.themes import DARK_THEME, ThemePalette
from wintools.widgets.tool_button import ToolButton


class GroupCard(QWidget):
    """Khung nhóm chức năng có viền nét đứt và tiêu đề icon + chữ nghiêng."""

    def __init__(self, group: ToolGroup, parent=None) -> None:
        super().__init__(parent)
        self.group = group
        self._theme: ThemePalette = DARK_THEME
        self.buttons: list[ToolButton] = []
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        self._header_widget = QWidget(self)
        self._header_widget.setStyleSheet("background: transparent;")
        header_layout = QHBoxLayout(self._header_widget)
        header_layout.setContentsMargins(6, 0, 6, 0)
        header_layout.setSpacing(6)

        self._icon_label = QLabel(self._header_widget)
        self._icon_label.setFixedSize(16, 16)
        self._icon_label.setPixmap(get_pixmap(group.icon, size=15))
        self._icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self._title_label = QLabel(group.title, self._header_widget)
        title_font = QFont("Segoe UI", 10)
        title_font.setPixelSize(13)
        title_font.setItalic(True)
        title_font.setWeight(QFont.Weight.DemiBold)
        self._title_label.setFont(title_font)

        header_layout.addWidget(self._icon_label)
        header_layout.addWidget(self._title_label)
        self._header_widget.adjustSize()
        self._header_widget.move(14, 0)

        self._grid = QGridLayout(self)
        self._grid.setContentsMargins(12, 23, 12, 12)
        self._grid.setHorizontalSpacing(9)
        self._grid.setVerticalSpacing(8)

        for col in range(group.columns):
            self._grid.setColumnStretch(col, 1)

        for idx, item in enumerate(group.items):
            btn = ToolButton(item, self)
            row = idx // group.columns
            col = idx % group.columns
            self._grid.addWidget(btn, row, col)
            self.buttons.append(btn)

    def apply_theme(self, theme: ThemePalette) -> None:
        self._theme = theme
        self._title_label.setStyleSheet(
            f"background: transparent; color: {theme.card_title_color};"
        )
        for btn in self.buttons:
            btn.apply_theme(theme)
        self.update()

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._header_widget.adjustSize()
        self._header_widget.move(14, 0)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        top_offset = 10.5
        card_rect = QRectF(0.5, top_offset, self.width() - 1.0, self.height() - top_offset - 0.5)

        bg_path = QPainterPath()
        bg_path.addRoundedRect(card_rect, 10.0, 10.0)
        painter.fillPath(bg_path, QColor(self._theme.card_bg))

        # Cắt vùng tiêu đề khỏi clip region để viền nét đứt ngắt gọn hai bên tiêu đề
        header_geo = self._header_widget.geometry().adjusted(-2, 0, 2, 2)
        full_region = QRegion(self.rect())
        clipped_region = full_region.subtracted(QRegion(header_geo))
        painter.setClipRegion(clipped_region)

        pen = QPen(QColor(self._theme.card_border), 1.1)
        pen.setStyle(Qt.PenStyle.CustomDashLine)
        pen.setDashPattern([4.0, 3.0])
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRoundedRect(card_rect, 10.0, 10.0)
        painter.end()
