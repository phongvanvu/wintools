"""Hộp thoại kiểm tra thông tin hệ thống thực tế (chạy nền bằng QThread)."""

from __future__ import annotations

import ctypes
import platform
import subprocess
from datetime import datetime

import psutil
from PySide6.QtCore import QThread, Qt, Signal
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
)

from wintools.icons import get_pixmap
from wintools.themes import ThemePalette, build_dialog_stylesheet


def _format_bytes(num_bytes: int) -> str:
    gb = num_bytes / (1024**3)
    return f"{gb:.1f} GB"


def _run_powershell_lines(script: str) -> list[str]:
    try:
        creation_flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        proc = subprocess.run(
            ["powershell", "-NoProfile", "-Command", script],
            capture_output=True,
            text=True,
            timeout=6,
            creationflags=creation_flags,
        )
        if proc.returncode == 0:
            return [line.strip() for line in proc.stdout.splitlines() if line.strip()]
    except (OSError, subprocess.SubprocessError):
        pass
    return []


def collect_system_report() -> str:
    """Thu thập thông tin cấu hình máy tính chỉ-đọc an toàn."""
    uname = platform.uname()
    is_admin = False
    try:
        is_admin = bool(ctypes.windll.shell32.IsUserAnAdmin())
    except AttributeError:
        pass

    mem = psutil.virtual_memory()
    boot_dt = datetime.fromtimestamp(psutil.boot_time()).strftime("%Y-%m-%d %H:%M:%S")
    cpu_cores = psutil.cpu_count(logical=False) or 0
    cpu_threads = psutil.cpu_count(logical=True) or 0

    ps_query = (
        "$os = Get-CimInstance Win32_OperatingSystem; "
        "$cs = Get-CimInstance Win32_ComputerSystem; "
        "$cpu = Get-CimInstance Win32_Processor | Select-Object -First 1; "
        "$bios = Get-CimInstance Win32_BIOS; "
        "$gpu = (Get-CimInstance Win32_VideoController | Select-Object -ExpandProperty Name) -join '; '; "
        "Write-Output ('OS|' + $os.Caption + ' (Build ' + $os.BuildNumber + ')'); "
        "Write-Output ('Model|' + $cs.Manufacturer + ' ' + $cs.Model); "
        "Write-Output ('CPU|' + $cpu.Name); "
        "Write-Output ('BIOS|' + $bios.SMBIOSBIOSVersion + ' (' + $bios.Manufacturer + ')'); "
        "Write-Output ('GPU|' + $gpu)"
    )
    cim_data: dict[str, str] = {}
    for line in _run_powershell_lines(ps_query):
        if "|" in line:
            k, v = line.split("|", 1)
            cim_data[k.strip()] = v.strip()

    lines = [
        f"Tên máy (Hostname) : {uname.node}",
        f"Quyền thực thi     : {'Administrator' if is_admin else 'Standard User'}",
        f"Hệ điều hành       : {cim_data.get('OS', f'{uname.system} {uname.release} ({uname.version})')}",
        f"Kiến trúc          : {uname.machine}",
        f"Hãng / Model       : {cim_data.get('Model', 'Không xác định')}",
        f"BIOS               : {cim_data.get('BIOS', 'Không xác định')}",
        f"CPU                : {cim_data.get('CPU', uname.processor or 'Không xác định')}",
        f"Số nhân / luồng    : {cpu_cores} Cores / {cpu_threads} Threads",
        f"GPU                : {cim_data.get('GPU', 'Không xác định')}",
        f"RAM                : {_format_bytes(mem.total)} (Đang dùng: {mem.percent:.0f}%)",
        f"Khởi động lúc      : {boot_dt}",
        "",
        "Phân vùng ổ đĩa:",
    ]

    for part in psutil.disk_partitions(all=False):
        if "cdrom" in part.opts.lower() or not part.fstype:
            continue
        try:
            usage = psutil.disk_usage(part.mountpoint)
            lines.append(
                f"  • {part.device:<5} [{part.fstype:<5}] "
                f"Tổng: {_format_bytes(usage.total):>8} | "
                f"Trống: {_format_bytes(usage.free):>8} ({100 - usage.percent:.0f}%)"
            )
        except OSError:
            continue

    return "\n".join(lines)


class _SysInfoWorker(QThread):
    finished_report = Signal(str)

    def run(self) -> None:
        self.finished_report.emit(collect_system_report())


class SysInfoDialog(QDialog):
    """Hộp thoại hiển thị thông tin cấu hình máy tính trực tiếp."""

    def __init__(self, theme: ThemePalette, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Check thông tin máy")
        self.setModal(True)
        self.resize(560, 420)
        self.setStyleSheet(build_dialog_stylesheet(theme))
        self._worker: _SysInfoWorker | None = None

        root = QVBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(10)

        card = QFrame(self)
        card.setObjectName("DialogCard")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(14, 14, 14, 14)
        card_layout.setSpacing(10)

        header = QHBoxLayout()
        header.setSpacing(10)
        icon_lbl = QLabel(card)
        icon_lbl.setFixedSize(24, 24)
        icon_lbl.setPixmap(get_pixmap("doc_info", size=22))
        title_lbl = QLabel("Thông tin cấu hình hệ thống", card)
        title_lbl.setObjectName("DialogTitle")
        header.addWidget(icon_lbl)
        header.addWidget(title_lbl, 1)
        card_layout.addLayout(header)

        self._output = QPlainTextEdit(card)
        self._output.setReadOnly(True)
        self._output.setPlainText("Đang thu thập thông tin phần cứng và hệ điều hành...")
        card_layout.addWidget(self._output, 1)

        root.addWidget(card, 1)

        btn_row = QHBoxLayout()
        self._refresh_btn = QPushButton("Làm mới", self)
        self._refresh_btn.setObjectName("DialogSecondaryBtn")
        self._refresh_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._refresh_btn.clicked.connect(self._load_info)

        self._copy_btn = QPushButton("Sao chép", self)
        self._copy_btn.setObjectName("DialogSecondaryBtn")
        self._copy_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._copy_btn.clicked.connect(self._copy_text)

        close_btn = QPushButton("Đóng", self)
        close_btn.setObjectName("DialogPrimaryBtn")
        close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        close_btn.clicked.connect(self.accept)

        btn_row.addWidget(self._refresh_btn)
        btn_row.addWidget(self._copy_btn)
        btn_row.addStretch(1)
        btn_row.addWidget(close_btn)
        root.addLayout(btn_row)

        self._load_info()

    def _load_info(self) -> None:
        self._refresh_btn.setEnabled(False)
        self._output.setPlainText("Đang thu thập thông tin phần cứng và hệ điều hành...")
        self._worker = _SysInfoWorker(self)
        self._worker.finished_report.connect(self._on_report_ready)
        self._worker.start()

    def _on_report_ready(self, report: str) -> None:
        self._output.setPlainText(report)
        self._refresh_btn.setEnabled(True)

    def _copy_text(self) -> None:
        QApplication.clipboard().setText(self._output.toPlainText())
        self._copy_btn.setText("Đã chép!")
