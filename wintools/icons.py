"""Render bộ icon SVG màu sắc nét hỗ trợ HiDPI cho tất cả nút và nhóm."""

from __future__ import annotations

from functools import lru_cache

from PySide6.QtCore import QByteArray, Qt
from PySide6.QtGui import QIcon, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer


_SVG_ICONS: dict[str, str] = {
    "app_gear": """
        <svg viewBox="0 0 24 24" fill="none">
          <path d="M12 8.6a3.4 3.4 0 1 0 0 6.8 3.4 3.4 0 0 0 0-6.8Z" fill="#CBD5E1"/>
          <path d="M19.4 13.5c.04-.5.04-1 0-1.5l2.1-1.6a.5.5 0 0 0 .12-.64l-2-3.46a.5.5 0 0 0-.6-.22l-2.48 1a7.4 7.4 0 0 0-1.3-.75l-.38-2.64A.5.5 0 0 0 14.37 3h-4.74a.5.5 0 0 0-.5.43l-.37 2.64c-.45.2-.89.45-1.3.75l-2.48-1a.5.5 0 0 0-.6.22l-2 3.46a.5.5 0 0 0 .12.64L4.6 12c-.04.5-.04 1 0 1.5l-2.1 1.6a.5.5 0 0 0-.12.64l2 3.46c.13.22.39.31.6.22l2.48-1c.41.3.85.55 1.3.75l.37 2.64c.04.25.25.43.5.43h4.74c.25 0 .46-.18.5-.43l.37-2.64c.45-.2.89-.45 1.3-.75l2.48 1a.5.5 0 0 0 .6-.22l2-3.46a.5.5 0 0 0-.12-.64l-2.1-1.5ZM12 15.6a3.6 3.6 0 1 1 0-7.2 3.6 3.6 0 0 1 0 7.2Z" fill="#94A3B8" stroke="#64748B" stroke-width="0.6"/>
        </svg>
    """,
    "moon_star": """
        <svg viewBox="0 0 24 24" fill="none">
          <path d="M16.8 14.8A6.8 6.8 0 0 1 9.2 7.2a6.9 6.9 0 0 1 .4-2.3A7.5 7.5 0 1 0 19.1 14.4c-.74.26-1.51.4-2.3.4Z" fill="#FBBF24"/>
          <path d="M17.5 4.2l.65 1.45 1.55.2-1.15 1.08.3 1.57-1.35-.75-1.35.75.3-1.57-1.15-1.08 1.55-.2.65-1.45Z" fill="#FDE047"/>
        </svg>
    """,
    "sun": """
        <svg viewBox="0 0 24 24" fill="none">
          <circle cx="12" cy="12" r="4.6" fill="#F59E0B"/>
          <g stroke="#F59E0B" stroke-width="2" stroke-linecap="round">
            <line x1="12" y1="2.5" x2="12" y2="5"/><line x1="12" y1="19" x2="12" y2="21.5"/>
            <line x1="2.5" y1="12" x2="5" y2="12"/><line x1="19" y1="12" x2="21.5" y2="12"/>
            <line x1="5.3" y1="5.3" x2="7.1" y2="7.1"/><line x1="16.9" y1="16.9" x2="18.7" y2="18.7"/>
            <line x1="18.7" y1="5.3" x2="16.9" y2="7.1"/><line x1="7.1" y1="16.9" x2="5.3" y2="18.7"/>
          </g>
        </svg>
    """,
    "group_system": """
        <svg viewBox="0 0 24 24" fill="none">
          <rect x="2.5" y="4" width="19" height="13" rx="2" fill="#38BDF8" stroke="#0284C7" stroke-width="1.2"/>
          <rect x="4.5" y="6" width="15" height="9" rx="1" fill="#0EA5E9"/>
          <path d="M9 20h6M12 17v3" stroke="#94A3B8" stroke-width="2" stroke-linecap="round"/>
        </svg>
    """,
    "group_backup": """
        <svg viewBox="0 0 24 24" fill="none">
          <path d="M4 4.5A1.5 1.5 0 0 1 5.5 3h11l3.5 3.5V19.5A1.5 1.5 0 0 1 18.5 21h-13A1.5 1.5 0 0 1 4 19.5v-15Z" fill="#8B5CF6"/>
          <rect x="7" y="3" width="8" height="5" rx="0.8" fill="#E2E8F0"/>
          <rect x="6.5" y="12.5" width="11" height="6.5" rx="1" fill="#F8FAFC"/>
          <line x1="8.5" y1="15" x2="15.5" y2="15" stroke="#94A3B8" stroke-width="1.3"/>
        </svg>
    """,
    "group_install": """
        <svg viewBox="0 0 24 24" fill="none">
          <path d="M9 6V4.5A1.5 1.5 0 0 1 10.5 3h3A1.5 1.5 0 0 1 15 4.5V6" stroke="#D97706" stroke-width="2"/>
          <rect x="3" y="6" width="18" height="14" rx="2.5" fill="#B45309"/>
          <path d="M3 11.5h18" stroke="#F59E0B" stroke-width="1.5"/>
          <rect x="10.2" y="10" width="3.6" height="3" rx="0.8" fill="#FDE047"/>
        </svg>
    """,
    "group_other": """
        <svg viewBox="0 0 24 24" fill="none">
          <path d="M9 7V5.5A1.5 1.5 0 0 1 10.5 4h3A1.5 1.5 0 0 1 15 5.5V7" stroke="#E11D48" stroke-width="2"/>
          <rect x="3" y="7" width="18" height="13" rx="2.5" fill="#F43F5E"/>
          <path d="M3 12h18" stroke="#FDA4AF" stroke-width="1.4"/>
          <rect x="10.5" y="10.8" width="3" height="2.6" rx="0.6" fill="#FEF08A"/>
        </svg>
    """,
    "doc_info": """
        <svg viewBox="0 0 24 24" fill="none">
          <path d="M6 3h8l4 4v14H6V3Z" fill="#E2E8F0" stroke="#94A3B8" stroke-width="1"/>
          <path d="M14 3v4h4" fill="#CBD5E1"/>
          <rect x="8.5" y="9.5" width="7" height="1.8" rx="0.8" fill="#F43F5E"/>
          <rect x="8.5" y="13" width="7" height="1.6" rx="0.8" fill="#64748B"/>
          <rect x="8.5" y="16" width="5" height="1.6" rx="0.8" fill="#64748B"/>
        </svg>
    """,
    "gear_purple": """
        <svg viewBox="0 0 24 24" fill="none">
          <circle cx="12" cy="12" r="7.2" fill="#A855F7" stroke="#7E22CE" stroke-width="1.2"/>
          <circle cx="12" cy="12" r="3" fill="#E9D5FF"/>
          <g stroke="#C084FC" stroke-width="2.4" stroke-linecap="round">
            <line x1="12" y1="2.8" x2="12" y2="4.6"/><line x1="12" y1="19.4" x2="12" y2="21.2"/>
            <line x1="2.8" y1="12" x2="4.6" y2="12"/><line x1="19.4" y1="12" x2="21.2" y2="12"/>
          </g>
        </svg>
    """,
    "globe_blue": """
        <svg viewBox="0 0 24 24" fill="none">
          <circle cx="12" cy="12" r="9" fill="#0EA5E9"/>
          <ellipse cx="12" cy="12" rx="4.2" ry="9" stroke="#BAE6FD" stroke-width="1.4"/>
          <line x1="3" y1="12" x2="21" y2="12" stroke="#BAE6FD" stroke-width="1.4"/>
          <path d="M5 8h14M5 16h14" stroke="#BAE6FD" stroke-width="1.1"/>
        </svg>
    """,
    "printer": """
        <svg viewBox="0 0 24 24" fill="none">
          <rect x="7" y="3.5" width="10" height="5" rx="1" fill="#CBD5E1"/>
          <rect x="3" y="8" width="18" height="9" rx="2" fill="#6366F1"/>
          <rect x="7" y="13.5" width="10" height="7" rx="1" fill="#F8FAFC" stroke="#94A3B8" stroke-width="0.8"/>
          <circle cx="17.5" cy="10.8" r="1" fill="#4ADE80"/>
        </svg>
    """,
    "shield_lock": """
        <svg viewBox="0 0 24 24" fill="none">
          <path d="M12 2.8 4.5 6v5.6c0 4.8 3.2 8.9 7.5 10.1 4.3-1.2 7.5-5.3 7.5-10.1V6L12 2.8Z" fill="#2563EB"/>
          <path d="M12 2.8v18.9c4.3-1.2 7.5-5.3 7.5-10.1V6L12 2.8Z" fill="#60A5FA"/>
        </svg>
    """,
    "shield_blue": """
        <svg viewBox="0 0 24 24" fill="none">
          <path d="M12 2.8 4.5 6v5.6c0 4.8 3.2 8.9 7.5 10.1 4.3-1.2 7.5-5.3 7.5-10.1V6L12 2.8Z" fill="#1D4ED8"/>
          <path d="M12 2.8v18.9c4.3-1.2 7.5-5.3 7.5-10.1V6L12 2.8Z" fill="#38BDF8"/>
          <path d="M9.3 12.2l1.8 1.8 3.7-4" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
    """,
    "key_gold": """
        <svg viewBox="0 0 24 24" fill="none">
          <circle cx="8" cy="15.5" r="4.2" fill="#F59E0B" stroke="#FCD34D" stroke-width="1.2"/>
          <circle cx="7.4" cy="16" r="1.4" fill="#1E293B"/>
          <path d="M11 12.5 19.5 4M17 6.5l2.3 2.3M14.8 8.7l2 2" stroke="#FBBF24" stroke-width="2.4" stroke-linecap="round"/>
        </svg>
    """,
    "wifi_dish": """
        <svg viewBox="0 0 24 24" fill="none">
          <path d="M5.5 14.5a6.5 6.5 0 0 1 9-9l-9 9Z" fill="#94A3B8"/>
          <path d="M13 8l4.5-4.5" stroke="#E2E8F0" stroke-width="1.8" stroke-linecap="round"/>
          <circle cx="18" cy="3.5" r="1.3" fill="#38BDF8"/>
          <path d="M8 14.5l-2 6h8l-2-6" fill="#64748B"/>
          <path d="M15 9.5a5 5 0 0 1 0 7M17.8 7.2a8 8 0 0 1 0 11.4" stroke="#38BDF8" stroke-width="1.6" stroke-linecap="round"/>
        </svg>
    """,
    "monitor_driver": """
        <svg viewBox="0 0 24 24" fill="none">
          <rect x="2.5" y="4" width="19" height="13" rx="2" fill="#334155" stroke="#64748B" stroke-width="1"/>
          <rect x="4.5" y="6" width="15" height="9" rx="1" fill="#38BDF8"/>
          <path d="M9 20h6M12 17v3" stroke="#94A3B8" stroke-width="2" stroke-linecap="round"/>
        </svg>
    """,
    "floppy_disk": """
        <svg viewBox="0 0 24 24" fill="none">
          <path d="M4 4.5A1.5 1.5 0 0 1 5.5 3h11l3.5 3.5V19.5A1.5 1.5 0 0 1 18.5 21h-13A1.5 1.5 0 0 1 4 19.5v-15Z" fill="#7C3AED"/>
          <rect x="7.5" y="3" width="7.5" height="5" rx="0.8" fill="#E2E8F0"/>
          <rect x="6.5" y="12.5" width="11" height="6.5" rx="1" fill="#F8FAFC"/>
        </svg>
    """,
    "folder_yellow": """
        <svg viewBox="0 0 24 24" fill="none">
          <path d="M3 6.5A2 2 0 0 1 5 4.5h4.5l2 2H19a2 2 0 0 1 2 2v9.5a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V6.5Z" fill="#F59E0B"/>
          <path d="M3 9h18v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V9Z" fill="#FBBF24"/>
        </svg>
    """,
    "doc_scroll": """
        <svg viewBox="0 0 24 24" fill="none">
          <path d="M6 4h11a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6a2 2 0 0 1 1-2Z" fill="#FDE68A" stroke="#D97706" stroke-width="1"/>
          <line x1="8.5" y1="8.5" x2="15.5" y2="8.5" stroke="#B45309" stroke-width="1.5" stroke-linecap="round"/>
          <line x1="8.5" y1="12" x2="15.5" y2="12" stroke="#B45309" stroke-width="1.5" stroke-linecap="round"/>
          <line x1="8.5" y1="15.5" x2="13" y2="15.5" stroke="#B45309" stroke-width="1.5" stroke-linecap="round"/>
        </svg>
    """,
    "tools_wrench": """
        <svg viewBox="0 0 24 24" fill="none">
          <path d="M14.7 6.3a4 4 0 0 0-5.4 5.4l-5.1 5.1a1.6 1.6 0 0 0 2.3 2.3l5.1-5.1a4 4 0 0 0 5.4-5.4l-2.3 2.3-2.3-2.3 2.3-2.3Z" fill="#94A3B8"/>
          <path d="M5 5l14 14" stroke="#60A5FA" stroke-width="2.4" stroke-linecap="round"/>
          <path d="M4.2 6.8l2.6-2.6 2 2-2.6 2.6-2-2Z" fill="#38BDF8"/>
        </svg>
    """,
    "briefcase": """
        <svg viewBox="0 0 24 24" fill="none">
          <path d="M9 6V4.5A1.5 1.5 0 0 1 10.5 3h3A1.5 1.5 0 0 1 15 4.5V6" stroke="#D97706" stroke-width="2"/>
          <rect x="3" y="6" width="18" height="14" rx="2.5" fill="#92400E"/>
          <path d="M3 11.5h18" stroke="#D97706" stroke-width="1.4"/>
          <rect x="10.2" y="10" width="3.6" height="3" rx="0.8" fill="#FBBF24"/>
        </svg>
    """,
    "sparkles": """
        <svg viewBox="0 0 24 24" fill="none">
          <path d="M12 3l1.7 4.8L18.5 9.5l-4.8 1.7L12 16l-1.7-4.8L5.5 9.5l4.8-1.7L12 3Z" fill="#FBBF24"/>
          <path d="M18 14l.9 2.5 2.5.9-2.5.9L18 21l-.9-2.7-2.5-.9 2.5-.9L18 14Z" fill="#FDE047"/>
          <path d="M6 15l.7 1.8 1.8.7-1.8.7L6 20l-.7-1.8-1.8-.7 1.8-.7L6 15Z" fill="#FB923C"/>
        </svg>
    """,
    "gift_box": """
        <svg viewBox="0 0 24 24" fill="none">
          <rect x="4" y="9" width="16" height="11" rx="1.5" fill="#F59E0B"/>
          <rect x="3" y="6.5" width="18" height="3.2" rx="1" fill="#FBBF24"/>
          <rect x="10.5" y="6.5" width="3" height="13.5" fill="#EF4444"/>
          <path d="M12 6.5c-2.5-3-5.2-1.8-4.5.2.5 1.3 2.7.9 4.5-.2Zm0 0c2.5-3 5.2-1.8 4.5.2-.5 1.3-2.7.9-4.5-.2Z" fill="#EF4444"/>
        </svg>
    """,
    "trash_bin": """
        <svg viewBox="0 0 24 24" fill="none">
          <path d="M5 6h14l-1.2 14a1.5 1.5 0 0 1-1.5 1.4H7.7A1.5 1.5 0 0 1 6.2 20L5 6Z" fill="#94A3B8"/>
          <path d="M4 5.5h16" stroke="#CBD5E1" stroke-width="2" stroke-linecap="round"/>
          <path d="M9.5 3.5h5" stroke="#CBD5E1" stroke-width="1.8" stroke-linecap="round"/>
          <line x1="9.5" y1="9.5" x2="9.8" y2="17.5" stroke="#475569" stroke-width="1.5" stroke-linecap="round"/>
          <line x1="12" y1="9.5" x2="12" y2="17.5" stroke="#475569" stroke-width="1.5" stroke-linecap="round"/>
          <line x1="14.5" y1="9.5" x2="14.2" y2="17.5" stroke="#475569" stroke-width="1.5" stroke-linecap="round"/>
        </svg>
    """,
    "eye_manage": """
        <svg viewBox="0 0 24 24" fill="none">
          <path d="M2.5 12s3.5-6 9.5-6 9.5 6 9.5 6-3.5 6-9.5 6-9.5-6-9.5-6Z" fill="#F8FAFC" stroke="#94A3B8" stroke-width="1.2"/>
          <circle cx="12" cy="12" r="3.6" fill="#6366F1"/>
          <circle cx="12" cy="12" r="1.5" fill="#0F172A"/>
        </svg>
    """,
    "refresh_sync": """
        <svg viewBox="0 0 24 24" fill="none">
          <rect x="3" y="3" width="18" height="18" rx="4" fill="#2563EB"/>
          <path d="M7.5 11a4.6 4.6 0 0 1 8.2-2.2M16.5 13a4.6 4.6 0 0 1-8.2 2.2" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round"/>
          <path d="M16 5.5v3.6h-3.6M8 18.5v-3.6h3.6" stroke="#FFFFFF" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
    """,
    "clipboard_sku": """
        <svg viewBox="0 0 24 24" fill="none">
          <rect x="5" y="4.5" width="14" height="16.5" rx="2" fill="#D97706"/>
          <rect x="7" y="6.5" width="10" height="12.5" rx="1" fill="#FEF3C7"/>
          <rect x="9" y="3" width="6" height="2.8" rx="1" fill="#94A3B8"/>
          <line x1="9" y1="10" x2="15" y2="10" stroke="#92400E" stroke-width="1.4" stroke-linecap="round"/>
          <line x1="9" y1="13" x2="15" y2="13" stroke="#92400E" stroke-width="1.4" stroke-linecap="round"/>
          <line x1="9" y1="16" x2="13" y2="16" stroke="#92400E" stroke-width="1.4" stroke-linecap="round"/>
        </svg>
    """,
    "search_magnifier": """
        <svg viewBox="0 0 24 24" fill="none">
          <circle cx="10.5" cy="10.5" r="5.8" fill="#38BDF8" fill-opacity="0.35" stroke="#60A5FA" stroke-width="2.2"/>
          <path d="M15 15l4.8 4.8" stroke="#94A3B8" stroke-width="2.8" stroke-linecap="round"/>
        </svg>
    """,
    "disk_cd": """
        <svg viewBox="0 0 24 24" fill="none">
          <circle cx="12" cy="12" r="9" fill="#CBD5E1"/>
          <path d="M12 3a9 9 0 0 1 8 4.9L12 12V3Z" fill="#60A5FA" fill-opacity="0.7"/>
          <path d="M12 21a9 9 0 0 1-8-4.9L12 12v9Z" fill="#F472B6" fill-opacity="0.65"/>
          <circle cx="12" cy="12" r="3" fill="#475569"/>
          <circle cx="12" cy="12" r="1.4" fill="#0F172A"/>
        </svg>
    """,
    "lightning": """
        <svg viewBox="0 0 24 24" fill="none">
          <path d="M13.5 2.5 5.5 13.5h5.8l-1.3 8 8.5-11.5h-5.8l.8-7.5Z" fill="#F59E0B" stroke="#FDE047" stroke-width="0.8" stroke-linejoin="round"/>
        </svg>
    """,
    "notepad_edit": """
        <svg viewBox="0 0 24 24" fill="none">
          <rect x="4.5" y="3.5" width="13" height="17" rx="1.8" fill="#F8FAFC" stroke="#94A3B8" stroke-width="1"/>
          <line x1="7.5" y1="8" x2="14.5" y2="8" stroke="#64748B" stroke-width="1.4" stroke-linecap="round"/>
          <line x1="7.5" y1="11.5" x2="14.5" y2="11.5" stroke="#64748B" stroke-width="1.4" stroke-linecap="round"/>
          <line x1="7.5" y1="15" x2="11.5" y2="15" stroke="#64748B" stroke-width="1.4" stroke-linecap="round"/>
          <path d="M13.5 16.5l5.5-5.5 1.8 1.8-5.5 5.5-2.3.5.5-2.3Z" fill="#F97316"/>
        </svg>
    """,
}


@lru_cache(maxsize=128)
def get_pixmap(name: str, size: int = 16, dpr: float = 2.0) -> QPixmap:
    """Render SVG thành QPixmap nét cao theo device pixel ratio."""
    svg_str = _SVG_ICONS.get(name, _SVG_ICONS["app_gear"]).strip()
    renderer = QSvgRenderer(QByteArray(svg_str.encode("utf-8")))
    px_size = max(1, int(round(size * dpr)))
    pixmap = QPixmap(px_size, px_size)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    renderer.render(painter)
    painter.end()
    pixmap.setDevicePixelRatio(dpr)
    return pixmap


def get_icon(name: str, size: int = 16) -> QIcon:
    """Trả về QIcon đa độ phân giải."""
    icon = QIcon()
    icon.addPixmap(get_pixmap(name, size=size, dpr=1.0))
    icon.addPixmap(get_pixmap(name, size=size, dpr=2.0))
    return icon
