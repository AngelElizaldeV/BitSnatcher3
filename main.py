import sys
from pathlib import Path

from PyQt6.QtWidgets import QApplication

from app.window import MainWindow


def resource_path(relative_path: str) -> Path:
    if hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS) / relative_path

    return Path(__file__).resolve().parent / relative_path


def main():
    app = QApplication(sys.argv)

    style_path = resource_path("assets/style.qss")

    if style_path.exists():
        with open(style_path, "r", encoding="utf-8") as f:
            app.setStyleSheet(f.read())

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()