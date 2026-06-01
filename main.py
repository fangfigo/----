import sys
import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE_DIR)


def _log(msg: str):
    try:
        with open(os.path.join(BASE_DIR, "debug.log"), "a", encoding="utf-8") as f:
            f.write(f"[{datetime.now().strftime('%H:%M:%S')}] MAIN: {msg}\n")
    except Exception:
        pass

from PySide6.QtWidgets import QApplication, QMessageBox
from PySide6.QtCore import Qt

from store import ClipboardStore
from monitor import ClipboardMonitor
from main_window import MainWindow
from tray import TrayManager
from settings_dialog import SettingsDialog


class App:
    def __init__(self):
        self._app = QApplication(sys.argv)
        self._app.setQuitOnLastWindowClosed(False)

        self._store = ClipboardStore()
        self._window = MainWindow(self._store)

        # close → hide to tray
        self._window.closeEvent = self._on_window_close

        # tray
        self._tray = TrayManager()
        self._tray.show_window.connect(self._toggle_window)
        self._tray.open_settings.connect(self._open_settings)
        self._tray.quit_app.connect(self._quit)
        self._tray.register_hotkey()

        # clipboard monitor
        self._monitor = ClipboardMonitor(self._app, interval_ms=500)
        self._monitor.new_item.connect(self._on_new_item)
        self._monitor.start()

        # initial cleanup
        self._store.cleanup_expired()

        # show window on startup
        self._window.show()
        _log(f"App init done, window visible={self._window.isVisible()}, "
             f"stats={self._store.get_stats()}")

    # ── slots ─────────────────────────────────────────────

    def _toggle_window(self):
        if self._window.isVisible():
            self._window.hide()
        else:
            self._window.refresh()
            self._window.show()
            self._window.activateWindow()

    def _on_new_item(self, item_type: str, text: str, png: bytes):
        _id = self._store.add_item(item_type, text, png)
        _log(f"New item #{_id}: type={item_type}, visible={self._window.isVisible()}")
        if self._window.isVisible():
            self._window.refresh()

    def _on_window_close(self, event):
        event.ignore()
        self._window.hide()

    def _open_settings(self):
        dlg = SettingsDialog(self._store, self._window)
        if dlg.exec() == SettingsDialog.DialogCode.Accepted:
            self._window.refresh()

    def _quit(self):
        self._monitor.stop()
        self._app.quit()

    def run(self):
        try:
            self._app.exec()
        except KeyboardInterrupt:
            pass
        finally:
            self._monitor.stop()


if __name__ == "__main__":
    App().run()
