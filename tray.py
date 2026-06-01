from PySide6.QtWidgets import QSystemTrayIcon, QMenu, QApplication
from PySide6.QtGui import QIcon, QPixmap, QPainter, QColor, QFont, QAction
from PySide6.QtCore import QObject, Signal, Qt


def _make_tray_icon() -> QIcon:
    """Draw a simple clipboard icon programmatically."""
    pixmap = QPixmap(32, 32)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)

    # rounded rect background
    painter.setBrush(QColor("#2196F3"))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.drawRoundedRect(2, 4, 28, 26, 6, 6)

    # "C" letter
    painter.setPen(QColor("#FFFFFF"))
    painter.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
    painter.drawText(pixmap.rect(), Qt.AlignmentFlag.AlignCenter, "C")

    painter.end()
    return QIcon(pixmap)


class TrayManager(QObject):
    """Manages system tray icon, context menu, and global hotkey."""

    show_window = Signal()
    open_settings = Signal()
    quit_app = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._tray = QSystemTrayIcon(_make_tray_icon(), parent)
        self._tray.setToolTip("历史粘贴板")

        # context menu
        menu = QMenu()
        menu.addAction("显示窗口", self.show_window.emit)
        menu.addAction("设置", self.open_settings.emit)
        menu.addSeparator()
        menu.addAction("退出", self.quit_app.emit)
        self._tray.setContextMenu(menu)

        # left-click toggles window
        self._tray.activated.connect(self._on_activated)

        self._tray.show()

    def _on_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            self.show_window.emit()

    def register_hotkey(self):
        import keyboard
        keyboard.add_hotkey("alt+v", self.show_window.emit, suppress=False)

    def show_message(self, title: str, msg: str):
        self._tray.showMessage(title, msg, QSystemTrayIcon.MessageIcon.Information, 2000)
