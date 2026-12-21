# WinTools

Tiện ích hỗ trợ cài đặt Windows - Office xây dựng bằng **Python (`PySide6`)**.

## Giao diện & Tính năng
- Cửa sổ không viền bo góc, hỗ trợ **Dark / Light mode**, kéo di chuyển, thu nhỏ và đóng.
- Bố cục 4 nhóm (**Hệ thống**, **Sao lưu - Khôi phục**, **Cài đặt**, **Tiện ích khác**) với 27 nút chức năng, icon SVG màu và phím tắt `Alt + <ký tự gạch chân>`.
- Thanh chữ chạy (marquee) ở cuối cửa sổ.
- Nút **Check thông tin máy** đã tích hợp đọc thông tin phần cứng/hệ điều hành trực tiếp (`psutil` + PowerShell CIM).

## Chạy từ mã nguồn
```powershell
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

## Biên dịch file `.exe`
```powershell
.\.venv\Scripts\pip install pyinstaller
.\.venv\Scripts\pyinstaller.exe --noconfirm --clean WinTools.spec
```
File thực thi sẽ được tạo tại `dist\WinTools.exe`.
