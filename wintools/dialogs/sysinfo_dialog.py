"""Hộp thoại dashboard Thông tin hệ thống chi tiết (chạy nền bằng QThread)."""

from __future__ import annotations

import json
import os
import platform
import re
import shutil
import subprocess
import tempfile
import urllib.request
import webbrowser
import zipfile
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

import psutil
from PySide6.QtCore import QPoint, QThread, Qt, Signal
from PySide6.QtGui import QFont, QMouseEvent
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from wintools.themes import ThemePalette


@dataclass
class SystemInfoData:
    hostname: str = ""
    ip_address: str = "Không rõ"
    mac_address: str = "Không rõ"
    vendor: str = "Không rõ"
    board: str = "Không rõ"
    model: str = "Không rõ"
    serial: str = "Không rõ"
    bitlocker: str = "Không rõ"
    bios_hint: str = "F2/Del (BIOS)  |  F12 (Boot Menu)"
    os_text: str = "Không rõ"
    firmware: str = "Không rõ"
    secure_boot: str = "Không rõ"
    cpu_name: str = "Không rõ"
    cpu_detail: str = ""
    gpus: list[str] = field(default_factory=list)
    battery_text: str = "Chưa nhận diện được Pin (PC Desktop)"
    battery_ok: bool = True
    ram_total_gb: float = 0.0
    ram_used_slots: int = 0
    ram_total_slots: int = 0
    ram_modules: list[str] = field(default_factory=list)
    disks: list[str] = field(default_factory=list)
    manufacturer_url: str = "https://www.google.com"

    def to_plain_text(self) -> str:
        lines = [
            "=== THÔNG TIN HỆ THỐNG ===",
            f"Máy: {self.hostname} | IP: {self.ip_address} | MAC: {self.mac_address}",
            "",
            "[Thông tin chung]",
            f"Hãng/Board : {self.vendor} ({self.board})" if self.board else f"Hãng/Board : {self.vendor}",
            f"Model      : {self.model}",
            f"S/N Tag    : {self.serial}",
            f"BitLocker  : {self.bitlocker}",
            f"BIOS/Boot  : {self.bios_hint}",
            f"OS         : {self.os_text}",
            f"Firmware   : {self.firmware} | Secure Boot: {self.secure_boot}",
            "",
            "[Bộ xử lý (CPU)]",
            f"{self.cpu_name}",
            f"{self.cpu_detail}",
            "",
            "[Card đồ họa (GPU)]",
            *(self.gpus or ["Không xác định"]),
            "",
            "[Tình trạng Pin]",
            self.battery_text,
            "",
            f"[Bộ nhớ RAM - Tổng: {self.ram_total_gb:.1f} GB ({self.ram_used_slots}/{self.ram_total_slots} khe)]",
            *(self.ram_modules or ["Không đọc được chi tiết khe RAM"]),
            "",
            "[Ổ đĩa lưu trữ vật lý]",
            *(self.disks or ["Không xác định"]),
        ]
        return "\n".join(lines)


def _bios_hint_for(vendor: str) -> tuple[str, str]:
    v = vendor.lower()
    if "hp" in v or "hewlett" in v:
        return "F10 (BIOS)  |  F9 (Boot Menu)", "https://support.hp.com/"
    if "dell" in v:
        return "F2 (BIOS)  |  F12 (Boot Menu)", "https://www.dell.com/support/"
    if "lenovo" in v:
        return "F1/F2 (BIOS)  |  F12 (Boot Menu)", "https://pcsupport.lenovo.com/"
    if "asus" in v:
        return "F2/Del (BIOS)  |  F8 (Boot Menu)", "https://www.asus.com/support/"
    if "acer" in v:
        return "F2 (BIOS)  |  F12 (Boot Menu)", "https://www.acer.com/support/"
    if "msi" in v:
        return "Del (BIOS)  |  F11 (Boot Menu)", "https://www.msi.com/support/"
    if "gigabyte" in v:
        return "Del (BIOS)  |  F12 (Boot Menu)", "https://www.gigabyte.com/Support"
    return "F2/Del (BIOS)  |  F12 (Boot Menu)", "https://www.google.com/search?q=" + vendor.replace(" ", "+") + "+drivers"


def _run_ps_json(script: str, timeout: int = 12) -> dict[str, Any]:
    try:
        creation_flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        proc = subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", script],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            creationflags=creation_flags,
        )
        raw = proc.stdout.strip()
        if raw:
            return json.loads(raw)
    except (OSError, subprocess.SubprocessError, json.JSONDecodeError):
        pass
    return {}


_RAM_TYPES = {
    20: "DDR",
    21: "DDR2",
    24: "DDR3",
    26: "DDR4",
    34: "DDR5",
}
_FORM_FACTORS = {
    8: "DIMM",
    12: "SODIMM",
}


def collect_system_info() -> SystemInfoData:
    """Thu thập toàn bộ thông tin phần cứng & hệ điều hành chỉ-đọc."""
    uname = platform.uname()
    mem = psutil.virtual_memory()
    data = SystemInfoData(
        hostname=uname.node,
        ram_total_gb=mem.total / (1024**3),
    )

    ps_script = r"""
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$ErrorActionPreference = 'SilentlyContinue'
$cs = Get-CimInstance Win32_ComputerSystem
$bb = Get-CimInstance Win32_BaseBoard
$bios = Get-CimInstance Win32_BIOS
$os = Get-CimInstance Win32_OperatingSystem
$cpu = Get-CimInstance Win32_Processor | Select-Object -First 1
$gpus = @(Get-CimInstance Win32_VideoController | ForEach-Object {
    [pscustomobject]@{
        Name = $_.Name
        Driver = $_.DriverVersion
        VRAM = if ($_.AdapterRAM) { [math]::Round($_.AdapterRAM / 1GB, 1) } else { 0 }
    }
})
$memArr = Get-CimInstance Win32_PhysicalMemoryArray | Select-Object -First 1
$ramSlots = @(Get-CimInstance Win32_PhysicalMemory | ForEach-Object {
    [pscustomobject]@{
        Locator = $_.DeviceLocator
        CapacityGB = [math]::Round($_.Capacity / 1GB, 1)
        Speed = $_.ConfiguredClockSpeed
        MaxSpeed = $_.Speed
        Manufacturer = $_.Manufacturer
        PartNumber = ($_.PartNumber -as [string]).Trim()
        MemType = $_.SMBIOSMemoryType
        FormFactor = $_.FormFactor
    }
})
$disks = @(Get-PhysicalDisk | Sort-Object DeviceId | ForEach-Object {
    [pscustomobject]@{
        Id = $_.DeviceId
        Model = $_.FriendlyName
        SizeGB = [math]::Round($_.Size / 1GB, 0)
        MediaType = $_.MediaType
        BusType = $_.BusType
        Health = $_.HealthStatus
    }
})
if ($disks.Count -eq 0) {
    $disks = @(Get-CimInstance Win32_DiskDrive | Sort-Object Index | ForEach-Object {
        [pscustomobject]@{
            Id = $_.Index
            Model = $_.Model
            SizeGB = [math]::Round($_.Size / 1GB, 0)
            MediaType = $_.InterfaceType
            BusType = $_.InterfaceType
            Health = $_.Status
        }
    })
}
$net = Get-CimInstance Win32_NetworkAdapterConfiguration | Where-Object { $_.IPEnabled -and $_.DefaultIPGateway } | Select-Object -First 1
$ip = if ($net -and $net.IPAddress) { ($net.IPAddress | Where-Object { $_ -match '^\d+\.' } | Select-Object -First 1) } else { '' }
$mac = if ($net) { $net.MACAddress } else { '' }
$fw = $env:firmware_type
$sb = 'UNKNOWN'
try {
    $sbVal = Confirm-SecureBootUEFI
    $sb = if ($sbVal) { 'ON' } else { 'OFF' }
} catch {
    $sb = 'OFF'
}
$bl = 'UNKNOWN'
try {
    $blOut = manage-bde -status C: 2>$null
    if ($blOut -match 'Protection On|Bật') { $bl = 'ON' }
    elseif ($blOut -match 'Protection Off|Tắt') { $bl = 'OFF' }
} catch {
    $bl = 'UNKNOWN'
}
$ubr = (Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion').UBR
$dispVer = (Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion').DisplayVersion
[pscustomobject]@{
    Vendor = $cs.Manufacturer
    Model = $cs.Model
    BoardProduct = $bb.Product
    Serial = $bios.SerialNumber
    OSCaption = $os.Caption
    OSBuild = "$($os.BuildNumber).$ubr"
    OSDisplay = $dispVer
    OSArch = $os.OSArchitecture
    Firmware = $fw
    SecureBoot = $sb
    BitLocker = $bl
    CPUName = $cpu.Name
    CPUCores = $cpu.NumberOfCores
    CPUThreads = $cpu.NumberOfLogicalProcessors
    CPUClockGHz = if ($cpu.MaxClockSpeed) { [math]::Round($cpu.MaxClockSpeed / 1000, 2) } else { 0 }
    CPUL2MB = if ($cpu.L2CacheSize) { [math]::Round($cpu.L2CacheSize / 1024, 1) } else { 0 }
    CPUL3MB = if ($cpu.L3CacheSize) { [math]::Round($cpu.L3CacheSize / 1024, 1) } else { 0 }
    GPUs = $gpus
    TotalSlots = if ($memArr) { [int]$memArr.MemoryDevices } else { $ramSlots.Count }
    RAMSlots = $ramSlots
    Disks = $disks
    IP = $ip
    MAC = $mac
} | ConvertTo-Json -Depth 4 -Compress
"""
    raw = _run_ps_json(ps_script)

    data.vendor = (raw.get("Vendor") or uname.system).strip()
    data.board = (raw.get("BoardProduct") or "").strip()
    data.model = (raw.get("Model") or "Không rõ").strip()
    data.serial = (raw.get("Serial") or "Không rõ").strip()
    bl_map = {"ON": "Bật (C:)", "OFF": "Tắt", "UNKNOWN": "Chưa xác định (cần Admin)"}
    sb_map = {"ON": "BẬT", "OFF": "TẮT", "UNKNOWN": "Không rõ"}
    data.bitlocker = bl_map.get(raw.get("BitLocker"), "Không rõ")
    data.ip_address = (raw.get("IP") or "Không rõ").strip()
    data.mac_address = (raw.get("MAC") or "Không rõ").strip()

    hint, url = _bios_hint_for(data.vendor)
    data.bios_hint = hint
    data.manufacturer_url = url

    caption = (raw.get("OSCaption") or f"{uname.system} {uname.release}").strip()
    disp = (raw.get("OSDisplay") or "").strip()
    arch = (raw.get("OSArch") or uname.machine).strip()
    build = (raw.get("OSBuild") or "").strip()
    data.firmware = (raw.get("Firmware") or "UEFI").strip()
    data.secure_boot = sb_map.get(raw.get("SecureBoot"), "TẮT")
    data.os_text = f"{caption} {disp} ({arch}) - Build {build} | {data.firmware} (SB: {data.secure_boot})"

    data.cpu_name = (raw.get("CPUName") or uname.processor or "Không rõ").strip()
    cores = raw.get("CPUCores") or psutil.cpu_count(logical=False) or 0
    threads = raw.get("CPUThreads") or psutil.cpu_count(logical=True) or 0
    ghz = raw.get("CPUClockGHz") or 0
    l2 = raw.get("CPUL2MB") or 0
    l3 = raw.get("CPUL3MB") or 0
    data.cpu_detail = f"{cores} Nhân / {threads} Luồng @ {ghz:.2f} GHz  |  Cache L2: {l2}MB - L3: {l3}MB"

    for g in raw.get("GPUs") or []:
        name = (g.get("Name") or "GPU").strip()
        vram = g.get("VRAM") or 0
        driver = (g.get("Driver") or "").strip()
        vram_part = f" ({vram} GB)" if vram else ""
        drv_part = f" [Dr: {driver}]" if driver else ""
        data.gpus.append(f"{name}{vram_part}{drv_part}")

    bat = psutil.sensors_battery()
    if bat is None:
        data.battery_text = "Chưa nhận diện được Pin (PC Desktop)"
    else:
        state = "Đang sạc" if bat.power_plugged else "Đang dùng Pin"
        data.battery_text = f"Dung lượng hiện tại: {bat.percent:.0f}% ({state})"

    slots = raw.get("RAMSlots") or []
    data.ram_used_slots = len(slots)
    data.ram_total_slots = max(int(raw.get("TotalSlots") or 0), len(slots))
    for idx, s in enumerate(slots, 1):
        cap = s.get("CapacityGB") or 0
        mtype = _RAM_TYPES.get(int(s.get("MemType") or 0), "DDR")
        ff = _FORM_FACTORS.get(int(s.get("FormFactor") or 0), "DIMM")
        spd = s.get("Speed") or s.get("MaxSpeed") or 0
        mfg = (s.get("Manufacturer") or "").strip()
        part = (s.get("PartNumber") or "").strip()
        info = f"Slot {idx}: {cap:g}GB {mtype} {ff} @ {spd}MHz"
        if mfg or part:
            info += f"  |  {mfg} {part}".rstrip()
        data.ram_modules.append(info)

    for d in raw.get("Disks") or []:
        did = d.get("Id", "?")
        model = (d.get("Model") or "Disk").strip()
        size_gb = d.get("SizeGB") or 0
        bus = (d.get("BusType") or "").strip()
        media = (d.get("MediaType") or "").strip()
        health = (d.get("Health") or "").strip()
        health_vn = "Tốt" if health.lower() in ("healthy", "ok") else health
        tag_parts = [p for p in [f"{bus} {media}".strip(), health_vn] if p]
        tag = f" [{' | '.join(tag_parts)}]" if tag_parts else ""
        data.disks.append(f"Disk {did}: {model} - {size_gb} GB{tag}")

    return data


def _find_exe(exe_names: list[str]) -> str | None:
    """Tìm file thực thi trong PATH và các thư mục cài đặt phổ biến."""
    tools_dir = os.path.join(os.environ.get("LOCALAPPDATA", ""), "WinTools")
    for name in exe_names:
        found = shutil.which(name)
        if found:
            return found
        for base in (
            tools_dir,
            os.environ.get("ProgramFiles", ""),
            os.environ.get("ProgramFiles(x86)", ""),
            os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs"),
        ):
            if not base or not os.path.isdir(base):
                continue
            direct = os.path.join(base, name)
            if os.path.isfile(direct):
                return direct
            for root_dir in os.listdir(base):
                candidate = os.path.join(base, root_dir, name)
                if os.path.isfile(candidate):
                    return candidate
    return None


def _launch_or_open(exe_names: list[str], url: str) -> None:
    found = _find_exe(exe_names)
    if found:
        try:
            subprocess.Popen([found])
            return
        except OSError:
            pass
    webbrowser.open(url)


def collect_quick_info() -> SystemInfoData:
    """Lấy ngay thông tin cơ bản bằng Python thuần (< 50ms) để hiển thị tức thì."""
    uname = platform.uname()
    mem = psutil.virtual_memory()
    cores = psutil.cpu_count(logical=False) or 0
    threads = psutil.cpu_count(logical=True) or 0
    bat = psutil.sensors_battery()
    if bat is None:
        bat_text = "Chưa nhận diện được Pin (PC Desktop)"
    else:
        state = "Đang sạc" if bat.power_plugged else "Đang dùng Pin"
        bat_text = f"Dung lượng hiện tại: {bat.percent:.0f}% ({state})"

    return SystemInfoData(
        hostname=uname.node,
        os_text=f"{uname.system} {uname.release} ({uname.machine}) - Build {uname.version}",
        cpu_name=uname.processor or "Đang đọc CPU...",
        cpu_detail=f"{cores} Nhân / {threads} Luồng",
        battery_text=bat_text,
        ram_total_gb=mem.total / (1024**3),
    )


def _download_cpuz_portable() -> str | None:
    """Tải trực tiếp bản portable CPU-Z chính thức từ CPUID và giải nén vào %LOCALAPPDATA%\\WinTools\\cpuz."""
    target_dir = os.path.join(os.environ.get("LOCALAPPDATA", ""), "WinTools", "cpuz")
    os.makedirs(target_dir, exist_ok=True)
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

    zip_urls: list[str] = []
    try:
        req = urllib.request.Request("https://www.cpuid.com/softwares/cpu-z.html", headers=headers)
        with urllib.request.urlopen(req, timeout=15) as resp:
            page = resp.read().decode("utf-8", errors="ignore")
        matches = re.findall(r"https://download\.cpuid\.com/cpu-z/cpu-z_[0-9.]+-en\.zip", page)
        zip_urls.extend(dict.fromkeys(matches))
    except OSError:
        pass
    # Đường dẫn dự phòng nếu không lấy được trang chủ
    zip_urls.append("https://download.cpuid.com/cpu-z/cpu-z_2.15-en.zip")

    for url in zip_urls:
        try:
            with tempfile.NamedTemporaryFile(suffix=".zip", delete=False) as tmp:
                tmp_path = tmp.name
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=30) as resp, open(tmp_path, "wb") as out:
                shutil.copyfileobj(resp, out)
            with zipfile.ZipFile(tmp_path, "r") as zf:
                zf.extractall(target_dir)
            os.remove(tmp_path)
            for name in ("cpuz_x64.exe", "cpuz_x32.exe", "cpuz.exe"):
                candidate = os.path.join(target_dir, name)
                if os.path.isfile(candidate):
                    return candidate
        except (OSError, zipfile.BadZipFile):
            try:
                if "tmp_path" in locals() and os.path.exists(tmp_path):
                    os.remove(tmp_path)
            except OSError:
                pass
            continue
    return None


class _CpuzInstallWorker(QThread):
    status_changed = Signal(str)
    finished_install = Signal(bool, str)

    def run(self) -> None:
        creation_flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        exe = _find_exe(["cpuz_x64.exe", "cpuz.exe", "cpuz_x32.exe"])
        if exe:
            subprocess.Popen([exe])
            self.finished_install.emit(True, "Đã mở CPU-Z.")
            return

        # Thử cài bằng winget nếu máy có sẵn
        if shutil.which("winget"):
            self.status_changed.emit("Đang cài CPU-Z...")
            try:
                proc = subprocess.run(
                    [
                        "winget",
                        "install",
                        "--id",
                        "CPUID.CPU-Z",
                        "-e",
                        "--silent",
                        "--accept-package-agreements",
                        "--accept-source-agreements",
                    ],
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=120,
                    creationflags=creation_flags,
                )
                exe = _find_exe(["cpuz_x64.exe", "cpuz.exe", "cpuz_x32.exe"])
                if exe:
                    subprocess.Popen([exe])
                    self.finished_install.emit(True, "Đã cài và mở CPU-Z.")
                    return
                if proc.returncode == 0:
                    self.finished_install.emit(True, "Đã cài CPU-Z xong.")
                    return
            except (OSError, subprocess.SubprocessError):
                pass

        # Dự phòng: tải trực tiếp bản portable chính thức từ CPUID (không cần winget)
        self.status_changed.emit("Đang tải CPU-Z...")
        exe = _download_cpuz_portable()
        if exe:
            subprocess.Popen([exe])
            self.finished_install.emit(True, "Đã tải và mở CPU-Z.")
            return

        self.finished_install.emit(False, "Không thể cài/tải tự động CPU-Z.")


class _SysInfoWorker(QThread):
    finished_data = Signal(object)

    def run(self) -> None:
        self.finished_data.emit(collect_system_info())


class _InfoCard(QFrame):
    """Thẻ thông tin bo góc nhẹ giống bố cục dashboard."""

    def __init__(self, title: str, theme: ThemePalette, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("InfoCard")
        self.setStyleSheet(
            f"""
            QFrame#InfoCard {{
                background-color: {theme.card_bg};
                border: 1px solid {theme.btn_border};
                border-radius: 6px;
            }}
            """
        )
        self.layout_box = QVBoxLayout(self)
        self.layout_box.setContentsMargins(12, 10, 12, 10)
        self.layout_box.setSpacing(5)

        self.title_lbl = QLabel(title, self)
        f = QFont("Segoe UI", 10)
        f.setPixelSize(13)
        f.setWeight(QFont.Weight.Bold)
        self.title_lbl.setFont(f)
        self.title_lbl.setStyleSheet("color: #38bdf8; border: none; background: transparent;")
        self.layout_box.addWidget(self.title_lbl)


class SysInfoDialog(QDialog):
    """Dashboard thông tin hệ thống không viền bo góc."""

    def __init__(self, theme: ThemePalette, parent=None) -> None:
        super().__init__(parent)
        self._theme = theme
        self._data: SystemInfoData | None = None
        self._drag_offset: QPoint | None = None
        self._worker: _SysInfoWorker | None = None

        self.setWindowTitle("Thông tin hệ thống")
        self.setModal(True)
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setFixedWidth(740)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(6, 6, 6, 6)

        self._container = QFrame(self)
        self._container.setObjectName("SysInfoContainer")
        self._container.setStyleSheet(
            f"""
            QFrame#SysInfoContainer {{
                background-color: {theme.window_bg};
                border: 1.2px solid {theme.window_border};
                border-radius: 10px;
            }}
            QLabel {{
                color: {theme.btn_text};
                background: transparent;
                border: none;
            }}
            """
        )
        root = QVBoxLayout(self._container)
        root.setContentsMargins(16, 12, 16, 14)
        root.setSpacing(10)

        # Header
        header_row = QHBoxLayout()
        title_col = QVBoxLayout()
        title_col.setSpacing(2)

        hdr_title = QLabel("THÔNG TIN HỆ THỐNG", self._container)
        hdr_title.setStyleSheet(f"color: {theme.title_color}; font-size: 17px; font-weight: 800;")
        self._sub_hdr = QLabel("Đang thu thập thông tin máy tính...", self._container)
        self._sub_hdr.setStyleSheet(f"color: {theme.dialog_muted_text}; font-size: 12px;")
        title_col.addWidget(hdr_title)
        title_col.addWidget(self._sub_hdr)

        close_x = QPushButton("×", self._container)
        close_x.setFixedSize(28, 22)
        close_x.setCursor(Qt.CursorShape.PointingHandCursor)
        close_x.setStyleSheet(
            "QPushButton { background: #dc2626; color: #fff; border: none; border-radius: 6px; "
            "font-size: 15px; font-weight: 700; padding-bottom: 2px; }"
            "QPushButton:hover { background: #ef4444; }"
        )
        close_x.clicked.connect(self.accept)

        header_row.addLayout(title_col, 1)
        header_row.addWidget(close_x, 0, Qt.AlignmentFlag.AlignTop)
        root.addLayout(header_row)

        # Upper 2-column grid
        top_grid = QGridLayout()
        top_grid.setSpacing(10)
        top_grid.setColumnStretch(0, 1)
        top_grid.setColumnStretch(1, 1)

        # Left: Thông tin chung
        self._general_card = _InfoCard("💻 Thông tin chung", theme, self._container)
        self._general_grid = QGridLayout()
        self._general_grid.setHorizontalSpacing(10)
        self._general_grid.setVerticalSpacing(5)
        self._general_labels: dict[str, QLabel] = {}
        rows = [
            ("vendor", "Hãng/Board:"),
            ("model", "Model:"),
            ("serial", "S/N Tag:"),
            ("bitlocker", "BitLocker:"),
            ("bios", "BIOS/Boot:"),
            ("os", "OS:"),
        ]
        for r_idx, (key, label_txt) in enumerate(rows):
            k_lbl = QLabel(label_txt, self._general_card)
            k_lbl.setStyleSheet("font-weight: 700; font-size: 12px;")
            v_lbl = QLabel("...", self._general_card)
            v_lbl.setWordWrap(True)
            v_lbl.setStyleSheet("font-size: 12px;")
            if key == "bios":
                v_lbl.setStyleSheet("color: #f97316; font-weight: 600; font-size: 12px;")
            self._general_grid.addWidget(k_lbl, r_idx, 0, Qt.AlignmentFlag.AlignTop)
            self._general_grid.addWidget(v_lbl, r_idx, 1)
            self._general_labels[key] = v_lbl
        self._general_grid.setColumnStretch(1, 1)
        self._general_card.layout_box.addLayout(self._general_grid)
        self._general_card.layout_box.addStretch(1)
        top_grid.addWidget(self._general_card, 0, 0, 3, 1)

        # Right 1: CPU
        self._cpu_card = _InfoCard("🧠 Bộ xử lý (CPU)", theme, self._container)
        self._cpu_name_lbl = QLabel("...", self._cpu_card)
        self._cpu_name_lbl.setStyleSheet("color: #38bdf8; font-weight: 700; font-size: 13px;")
        self._cpu_detail_lbl = QLabel("...", self._cpu_card)
        self._cpu_detail_lbl.setWordWrap(True)
        self._cpu_detail_lbl.setStyleSheet(f"color: {theme.dialog_muted_text}; font-size: 11.5px;")
        self._cpu_card.layout_box.addWidget(self._cpu_name_lbl)
        self._cpu_card.layout_box.addWidget(self._cpu_detail_lbl)
        top_grid.addWidget(self._cpu_card, 0, 1)

        # Right 2: GPU
        self._gpu_card = _InfoCard("🎮 Card đồ họa (GPU)", theme, self._container)
        self._gpu_lbl = QLabel("...", self._gpu_card)
        self._gpu_lbl.setWordWrap(True)
        self._gpu_lbl.setStyleSheet("font-size: 11.5px;")
        self._gpu_card.layout_box.addWidget(self._gpu_lbl)
        top_grid.addWidget(self._gpu_card, 1, 1)

        # Right 3: Pin
        self._bat_card = _InfoCard("🔋 Tình trạng Pin", theme, self._container)
        self._bat_lbl = QLabel("...", self._bat_card)
        self._bat_lbl.setStyleSheet(f"color: {theme.subtitle_color}; font-weight: 600; font-size: 12px;")
        self._bat_card.layout_box.addWidget(self._bat_lbl)
        top_grid.addWidget(self._bat_card, 2, 1)

        root.addLayout(top_grid)

        # RAM Card
        self._ram_card = _InfoCard("💾 Bộ nhớ RAM", theme, self._container)
        self._ram_lbl = QLabel("Đang kiểm tra khe RAM...", self._ram_card)
        self._ram_lbl.setStyleSheet(
            f"color: {theme.subtitle_color}; font-family: 'Consolas', monospace; font-size: 12px;"
        )
        self._ram_free_lbl = QLabel("", self._ram_card)
        self._ram_free_lbl.setStyleSheet(
            f"color: {theme.dialog_muted_text}; font-style: italic; font-size: 11.5px;"
        )
        self._ram_card.layout_box.addWidget(self._ram_lbl)
        self._ram_card.layout_box.addWidget(self._ram_free_lbl)
        root.addWidget(self._ram_card)

        # Disk Card
        self._disk_card = _InfoCard("💿 Ổ đĩa lưu trữ vật lý", theme, self._container)
        self._disk_lbl = QLabel("Đang kiểm tra ổ đĩa...", self._disk_card)
        self._disk_lbl.setStyleSheet("font-family: 'Consolas', monospace; font-size: 12px;")
        self._disk_card.layout_box.addWidget(self._disk_lbl)
        root.addWidget(self._disk_card)

        # Bottom Action Buttons
        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)
        btn_style = (
            f"QPushButton {{ background-color: {theme.btn_bg}; color: {theme.btn_text}; "
            f"border: 1px solid {theme.btn_border}; border-radius: 7px; padding: 6px 10px; "
            "font-size: 12px; font-weight: 600; }}"
            f"QPushButton:hover {{ background-color: {theme.btn_bg_hover}; border-color: {theme.btn_border_hover}; }}"
        )

        self._cpuz_worker: _CpuzInstallWorker | None = None
        self._cpuz_btn = QPushButton("CPUZ", self._container)
        self._cpuz_btn.setStyleSheet(btn_style)
        self._cpuz_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._cpuz_btn.clicked.connect(self._handle_cpuz)
        btn_row.addWidget(self._cpuz_btn, 1)

        actions = [
            ("HWInfo", lambda: _launch_or_open(["HWiNFO64.exe", "HWiNFO32.exe"], "https://www.hwinfo.com/download/")),
            ("HDSentinel", lambda: _launch_or_open(["HDSentinel.exe"], "https://www.hdsentinel.com/download.php")),
            ("Web hãng", self._open_vendor_web),
            ("Xuất File", self._export_file),
        ]
        for label, cb in actions:
            b = QPushButton(label, self._container)
            b.setStyleSheet(btn_style)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.clicked.connect(cb)
            btn_row.addWidget(b, 1)

        self._copy_btn = QPushButton("Copy", self._container)
        self._copy_btn.setStyleSheet(btn_style)
        self._copy_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._copy_btn.clicked.connect(self._copy_report)
        btn_row.addWidget(self._copy_btn, 1)

        close_btn = QPushButton("Đóng", self._container)
        close_btn.setStyleSheet(btn_style)
        close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        close_btn.clicked.connect(self.accept)
        btn_row.addWidget(close_btn, 1)

        root.addLayout(btn_row)
        outer.addWidget(self._container)
        self.adjustSize()

        self._load_info()

    def _load_info(self) -> None:
        # Giai đoạn 1: hiển thị ngay thông tin cơ bản (< 50ms)
        self._apply_data(collect_quick_info())
        # Giai đoạn 2: nạp đầy đủ phần cứng qua CIM ở luồng nền
        self._worker = _SysInfoWorker(self)
        self._worker.finished_data.connect(self._apply_data)
        self._worker.start()

    def _handle_cpuz(self) -> None:
        self._cpuz_btn.setEnabled(False)
        self._cpuz_btn.setText("Kiểm tra...")
        self._cpuz_worker = _CpuzInstallWorker(self)
        self._cpuz_worker.status_changed.connect(self._cpuz_btn.setText)
        self._cpuz_worker.finished_install.connect(self._on_cpuz_done)
        self._cpuz_worker.start()

    def _on_cpuz_done(self, ok: bool, msg: str) -> None:
        self._cpuz_btn.setEnabled(True)
        self._cpuz_btn.setText("CPUZ")
        if not ok:
            webbrowser.open("https://www.cpuid.com/softwares/cpu-z.html")
        self._sub_hdr.setToolTip(msg)

    def _apply_data(self, d: SystemInfoData) -> None:
        self._data = d
        self._sub_hdr.setText(f"{d.hostname}   |   IP: {d.ip_address}   |   MAC: {d.mac_address}")
        self._general_labels["vendor"].setText(f"{d.vendor} ({d.board})" if d.board else d.vendor)
        self._general_labels["model"].setText(d.model)
        self._general_labels["serial"].setText(d.serial)
        self._general_labels["bitlocker"].setText(d.bitlocker)
        self._general_labels["bios"].setText(d.bios_hint)
        self._general_labels["os"].setText(d.os_text)

        self._cpu_name_lbl.setText(d.cpu_name)
        self._cpu_detail_lbl.setText(d.cpu_detail)
        self._gpu_lbl.setText("\n".join(d.gpus) if d.gpus else "Không xác định")
        self._bat_lbl.setText(d.battery_text)

        self._ram_card.title_lbl.setText(
            f"💾 Bộ nhớ RAM - Tổng: {d.ram_total_gb:.1f} GB ({d.ram_used_slots}/{d.ram_total_slots} khe)"
        )
        self._ram_lbl.setText("\n".join(d.ram_modules) if d.ram_modules else "Không đọc được thông tin khe RAM")
        empty = max(0, d.ram_total_slots - d.ram_used_slots)
        self._ram_free_lbl.setText(
            f">>> Còn trống: {empty} khe nâng cấp" if empty > 0 else ">>> Đã sử dụng hết khe RAM"
        )

        self._disk_lbl.setText("\n".join(d.disks) if d.disks else "Không xác định")
        self.adjustSize()

    def _open_vendor_web(self) -> None:
        if self._data:
            webbrowser.open(self._data.manufacturer_url)

    def _copy_report(self) -> None:
        if not self._data:
            return
        QApplication.clipboard().setText(self._data.to_plain_text())
        self._copy_btn.setText("Đã chép!")

    def _export_file(self) -> None:
        if not self._data:
            return
        default_name = f"SysInfo_{self._data.hostname}_{datetime.now().strftime('%Y%m%d_%H%M')}.txt"
        path, _ = QFileDialog.getSaveFileName(
            self, "Xuất thông tin hệ thống", default_name, "Text Files (*.txt)"
        )
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(self._data.to_plain_text())

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_offset = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if self._drag_offset is not None and (event.buttons() & Qt.MouseButton.LeftButton):
            self.move(event.globalPosition().toPoint() - self._drag_offset)
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        self._drag_offset = None
        super().mouseReleaseEvent(event)
