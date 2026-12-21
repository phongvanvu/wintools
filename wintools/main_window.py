"""Cửa sổ chính không viền bo góc tái hiện bố cục giao diện tham chiếu."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import QFrame, QMainWindow, QVBoxLayout, QWidget

from wintools.config import MARQUEE_TEXT, TOOL_GROUPS, ToolItem
from wintools.dialogs import SysInfoDialog, ToolDialog
from wintools.icons import get_icon
from wintools.themes import DARK_THEME, LIGHT_THEME, ThemePalette
from wintools.widgets import GroupCard, MarqueeLabel, TitleBar, ToolButton


class MainWindow(QMainWindow):
    """Cửa sổ chính WinTools với 4 nhóm nút, đổi Dark/Light và thanh chữ chạy."""

    def __init__(self) -> None:
        super().__init__()
        self._theme: ThemePalette = DARK_THEME
        self._cards: list[GroupCard] = []
        self._buttons: list[ToolButton] = []
        self._shortcuts: list[QShortcut] = []

        self.setWindowTitle("Tiện ích hỗ trợ cài đặt Windows - Office")
        self.setWindowIcon(get_icon("app_gear", size=24))
        self.setWindowFlags(
            Qt.WindowType.Window
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowMinimizeButtonHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)

        outer_widget = QWidget(self)
        outer_layout = QVBoxLayout(outer_widget)
        outer_layout.setContentsMargins(6, 6, 6, 6)
        outer_layout.setSpacing(0)

        self._container = QFrame(outer_widget)
        self._container.setObjectName("MainContainer")
        container_layout = QVBoxLayout(self._container)
        container_layout.setContentsMargins(14, 10, 14, 10)
        container_layout.setSpacing(7)

        self._title_bar = TitleBar(self._container)
        self._title_bar.theme_toggled.connect(self.toggle_theme)
        self._title_bar.minimize_requested.connect(self.showMinimized)
        self._title_bar.close_requested.connect(self.close)
        container_layout.addWidget(self._title_bar)

        used_mnemonics: set[str] = set()
        for group in TOOL_GROUPS:
            card = GroupCard(group, self._container)
            for btn in card.buttons:
                btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
                btn.clicked.connect(lambda _checked=False, b=btn: self._on_button_clicked(b))
                self._buttons.append(btn)
                key = btn.mnemonic_char.upper()
                if key and key not in used_mnemonics:
                    used_mnemonics.add(key)
                    # Hỗ trợ gõ trực tiếp phím gạch chân (không cần giữ Alt) và Alt+phím
                    direct_shortcut = QShortcut(QKeySequence(key), self)
                    direct_shortcut.setContext(Qt.ShortcutContext.WindowShortcut)
                    direct_shortcut.activated.connect(lambda b=btn: self._on_button_clicked(b))
                    self._shortcuts.append(direct_shortcut)

                    alt_shortcut = QShortcut(QKeySequence(f"Alt+{key}"), self)
                    alt_shortcut.setContext(Qt.ShortcutContext.WindowShortcut)
                    alt_shortcut.activated.connect(lambda b=btn: self._on_button_clicked(b))
                    self._shortcuts.append(alt_shortcut)
            self._cards.append(card)
            container_layout.addWidget(card)

        self._marquee = MarqueeLabel(MARQUEE_TEXT, self._container)
        container_layout.addWidget(self._marquee)

        outer_layout.addWidget(self._container)
        self.setCentralWidget(outer_widget)
        self.apply_theme(self._theme)
        self.setFixedWidth(652)
        self.adjustSize()
        self.setFixedSize(self.sizeHint())

    @property
    def current_theme(self) -> ThemePalette:
        return self._theme

    def toggle_theme(self) -> None:
        next_theme = LIGHT_THEME if self._theme.name == "dark" else DARK_THEME
        self.apply_theme(next_theme)

    def apply_theme(self, theme: ThemePalette) -> None:
        self._theme = theme
        self._container.setStyleSheet(
            f"""
            QFrame#MainContainer {{
                background-color: {theme.window_bg};
                border: 1.2px solid {theme.window_border};
                border-radius: 11px;
            }}
            """
        )
        self._title_bar.apply_theme(theme)
        for card in self._cards:
            card.apply_theme(theme)
        self._marquee.apply_theme(theme)

    def _set_active_button(self, target: ToolButton) -> None:
        for btn in self._buttons:
            btn.set_active(btn is target)

    def _on_button_clicked(self, button: ToolButton) -> None:
        self._set_active_button(button)
        self.open_tool_dialog(button.item)

    def open_tool_dialog(self, item: ToolItem) -> None:
        if item.handler == "sysinfo":
            dialog = SysInfoDialog(self._theme, self)
        else:
            dialog = ToolDialog(item, self._theme, self)
        dialog.exec()
