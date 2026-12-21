"""Điểm khởi chạy ứng dụng WinTools."""

from __future__ import annotations

import sys

from PySide6.QtGui import QFont
from PySide6.QtWidgets import QApplication

from wintools.icons import get_icon
from wintools.main_window import MainWindow


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("WinTools")
    app.setFont(QFont("Segoe UI", 9))
    app.setWindowIcon(get_icon("app_gear", size=24))

    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
