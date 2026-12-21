"""Bảng màu và QSS stylesheet cho chế độ Sáng / Tối."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ThemePalette:
    name: str
    window_bg: str
    window_border: str
    title_color: str
    subtitle_color: str
    card_bg: str
    card_border: str
    card_title_color: str
    btn_bg: str
    btn_bg_hover: str
    btn_bg_pressed: str
    btn_border: str
    btn_border_hover: str
    btn_focus_border: str
    btn_focus_bg: str
    btn_text: str
    footer_text: str
    toggle_bg: str
    toggle_bg_hover: str
    toggle_border: str
    dialog_bg: str
    dialog_surface: str
    dialog_muted_text: str
    accent: str


DARK_THEME = ThemePalette(
    name="dark",
    window_bg="#121316",
    window_border="#343844",
    title_color="#facc15",
    subtitle_color="#34d399",
    card_bg="#17191f",
    card_border="#3a3f4d",
    card_title_color="#f59e0b",
    btn_bg="#22252c",
    btn_bg_hover="#2b2f38",
    btn_bg_pressed="#1b1d23",
    btn_border="#363b47",
    btn_border_hover="#52596b",
    btn_focus_border="#38bdf8",
    btn_focus_bg="#212936",
    btn_text="#f1f5f9",
    footer_text="#b4bac6",
    toggle_bg="#20232b",
    toggle_bg_hover="#2b303b",
    toggle_border="#3d4352",
    dialog_bg="#16181e",
    dialog_surface="#1e2129",
    dialog_muted_text="#9ca3af",
    accent="#38bdf8",
)


LIGHT_THEME = ThemePalette(
    name="light",
    window_bg="#f1f5f9",
    window_border="#cbd5e1",
    title_color="#b45309",
    subtitle_color="#15803d",
    card_bg="#ffffff",
    card_border="#cbd5e1",
    card_title_color="#d97706",
    btn_bg="#f8fafc",
    btn_bg_hover="#e2e8f0",
    btn_bg_pressed="#cbd5e1",
    btn_border="#cbd5e1",
    btn_border_hover="#94a3b8",
    btn_focus_border="#0284c7",
    btn_focus_bg="#e0f2fe",
    btn_text="#0f172a",
    footer_text="#475569",
    toggle_bg="#e2e8f0",
    toggle_bg_hover="#cbd5e1",
    toggle_border="#94a3b8",
    dialog_bg="#f8fafc",
    dialog_surface="#ffffff",
    dialog_muted_text="#475569",
    accent="#0284c7",
)


def build_dialog_stylesheet(theme: ThemePalette) -> str:
    """QSS dùng chung cho các hộp thoại con theo theme hiện tại."""
    return f"""
        QDialog {{
            background-color: {theme.dialog_bg};
            color: {theme.btn_text};
        }}
        QFrame#DialogCard {{
            background-color: {theme.dialog_surface};
            border: 1px solid {theme.card_border};
            border-radius: 10px;
        }}
        QLabel#DialogTitle {{
            color: {theme.title_color};
            font-size: 15px;
            font-weight: 700;
        }}
        QLabel#DialogMuted {{
            color: {theme.dialog_muted_text};
            font-size: 12px;
        }}
        QPlainTextEdit {{
            background-color: {theme.window_bg};
            color: {theme.btn_text};
            border: 1px solid {theme.btn_border};
            border-radius: 8px;
            padding: 8px;
            font-family: "Consolas", "Cascadia Mono", monospace;
            font-size: 12px;
        }}
        QPushButton#DialogPrimaryBtn {{
            background-color: {theme.accent};
            color: #ffffff;
            border: none;
            border-radius: 7px;
            padding: 7px 16px;
            font-weight: 600;
            font-size: 12px;
        }}
        QPushButton#DialogPrimaryBtn:hover {{
            background-color: {theme.btn_focus_border};
        }}
        QPushButton#DialogSecondaryBtn {{
            background-color: {theme.btn_bg};
            color: {theme.btn_text};
            border: 1px solid {theme.btn_border};
            border-radius: 7px;
            padding: 7px 16px;
            font-size: 12px;
        }}
        QPushButton#DialogSecondaryBtn:hover {{
            background-color: {theme.btn_bg_hover};
            border-color: {theme.btn_border_hover};
        }}
    """
