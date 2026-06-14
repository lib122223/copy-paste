import sys
import threading

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QObject, Signal

from src import storage
from src.clipboard_monitor import ClipboardMonitor
from src.ui.main_window import MainWindow


class _HotkeySignal(QObject):
    triggered = Signal()


def main():
    storage.init_db()
    storage.cleanup_expired()

    app = QApplication(sys.argv)
    app.setApplicationName("ClipMemo")

    monitor = ClipboardMonitor(app)
    monitor.start()

    window = MainWindow()
    window.show()

    hotkey = _HotkeySignal()
    hotkey.triggered.connect(window.toggle_visibility)

    try:
        import keyboard
        keyboard.add_hotkey("ctrl+shift+v", hotkey.triggered.emit)
    except Exception:
        print("无法注册全局热键 Ctrl+Shift+V，请以管理员权限运行或检查 keyboard 库")

    app.exec()


if __name__ == "__main__":
    main()
