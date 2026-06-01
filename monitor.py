import hashlib
import os
from datetime import datetime
from PySide6.QtCore import QTimer, QObject, Signal, QBuffer, QIODevice
from PySide6.QtWidgets import QApplication

LOG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "debug.log")


def _log(msg: str):
    try:
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}\n")
    except Exception:
        pass


class ClipboardMonitor(QObject):
    new_item = Signal(str, str, bytes)

    def __init__(self, app: QApplication, interval_ms: int = 500):
        super().__init__()
        self._app = app
        self._last_text = ""
        self._last_image_hash = ""
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._check_clipboard)
        self._timer.setInterval(interval_ms)

    def start(self):
        _log("Monitor started")
        self._timer.start()

    def stop(self):
        _log("Monitor stopped")
        self._timer.stop()

    def is_running(self) -> bool:
        return self._timer.isActive()

    def _check_clipboard(self):
        try:
            clipboard = self._app.clipboard()
            mime = clipboard.mimeData()

            if mime.hasImage():
                image = mime.imageData()
                if image and not image.isNull():
                    png = self._qimage_to_png(image)
                    if png is None:
                        return
                    h = hashlib.sha256(png).hexdigest()
                    if h != self._last_image_hash:
                        self._last_image_hash = h
                        self._last_text = ""
                        _log(f"New image: hash={h[:16]}, size={len(png)}")
                        self.new_item.emit("image", None, png)
            else:
                text = clipboard.text()
                if text and text != self._last_text:
                    self._last_text = text
                    self._last_image_hash = ""
                    _log(f"New text: {text[:80]}")
                    self.new_item.emit("text", text, None)
        except Exception as e:
            _log(f"Error in _check_clipboard: {e}")

    @staticmethod
    def _qimage_to_png(qimage) -> bytes:
        buffer = QBuffer()
        buffer.open(QIODevice.OpenModeFlag.WriteOnly)
        if not qimage.save(buffer, "PNG"):
            return None
        buffer.close()
        data = buffer.data()
        return bytes(data) if not isinstance(data, bytes) else data
