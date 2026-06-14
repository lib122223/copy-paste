from PySide6.QtCore import QObject, QTimer, QByteArray, QBuffer, QIODevice
from PySide6.QtGui import QClipboard, QImage
from PySide6.QtWidgets import QApplication

from . import storage


class ClipboardMonitor(QObject):
    def __init__(self, app: QApplication, parent=None):
        super().__init__(parent)
        self._app = app
        self._clipboard = app.clipboard()
        self._last_text = ""
        self._last_image_hash = ""
        self._paused = False

        self._timer = QTimer(self)
        self._timer.setInterval(500)
        self._timer.timeout.connect(self._poll)

    def start(self):
        if self._clipboard.text():
            self._last_text = self._clipboard.text()
        if self._clipboard.image() and not self._clipboard.image().isNull():
            self._last_image_hash = str(self._clipboard.image().cacheKey())
        self._timer.start()

    def stop(self):
        self._timer.stop()

    def pause(self):
        self._paused = True

    def resume(self):
        self._paused = False

    def _poll(self):
        if self._paused:
            return

        blacklist = storage.get_blacklist()
        source = _foreground_app() if blacklist else ""

        if blacklist:
            blocked = False
            for app in blacklist:
                if app.lower() in source.lower():
                    blocked = True
                    break
            if blocked:
                return

        text = self._clipboard.text()
        if text and text != self._last_text:
            self._last_text = text
            self._last_image_hash = ""
            storage.add_text(text, source)

        image = self._clipboard.image()
        if image and not image.isNull():
            h = str(image.cacheKey())
            if h != self._last_image_hash:
                self._last_image_hash = h
                self._last_text = ""
                ba = _image_to_png_bytes(image)
                if ba:
                    storage.add_image(ba, source)


def _image_to_png_bytes(image: QImage) -> bytes | None:
    ba = QByteArray()
    buf = QBuffer(ba)
    buf.open(QIODevice.OpenModeFlag.WriteOnly)
    if image.save(buf, "PNG"):
        return bytes(ba)
    return None


def _foreground_app() -> str:
    try:
        import win32gui
        import win32process

        hwnd = win32gui.GetForegroundWindow()
        _, pid = win32process.GetWindowThreadProcessId(hwnd)
        import ctypes
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.OpenProcess(0x0400 | 0x0010, False, pid)
        if handle:
            buf = ctypes.create_unicode_buffer(260)
            kernel32.QueryFullProcessImageNameW(handle, 0, buf, None)
            kernel32.CloseHandle(handle)
            name = buf.value.split("\\")[-1]
            if name:
                return name
    except Exception:
        pass
    return ""
