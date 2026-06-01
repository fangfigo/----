import os
from datetime import datetime

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QScrollArea,
    QFrame, QLabel, QPushButton, QStatusBar, QMainWindow, QSizePolicy,
)
from PySide6.QtCore import Qt, QTimer, QEvent, Signal
from PySide6.QtGui import QPixmap, QFont

from store import ClipboardStore


def _log(msg: str):
    try:
        log_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "debug.log")
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(f"[{datetime.now().strftime('%H:%M:%S')}] WIN: {msg}\n")
    except Exception:
        pass

# ── colour palette (from design-spec) ────────────────────
BLUE_50 = "#E3F2FD"
BLUE_500 = "#2196F3"
GRAY_900 = "#212121"
GRAY_600 = "#757575"
RED_500 = "#F44336"
CARD_SHADOW = "0 1px 3px rgba(0,0,0,0.08)"
CARD_SHADOW_HOVER = "0 2px 6px rgba(0,0,0,0.12)"


def _card_style(pinned: bool = False) -> str:
    bg = BLUE_50 if pinned else "#FFFFFF"
    left_border = f"border-left: 3px solid {BLUE_500};" if pinned else ""
    return f"""
        background-color: {bg};
        border-radius: 8px;
        padding: 12px;
        border: 1px solid #E0E0E0;
        {left_border}
    """


class ClipboardCard(QFrame):
    clicked = Signal(dict)
    pin_toggled = Signal(int)
    delete_requested = Signal(int)

    def __init__(self, item: dict, store: ClipboardStore):
        super().__init__()
        self._item = item
        self._store = store
        self.setFixedHeight(100 if item["item_type"] == "text" else 220)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setStyleSheet(_card_style(item["pinned"]))
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(6)

        # top row: timestamp
        ts = QLabel(self._item["created_at"])
        ts.setStyleSheet(f"color: {GRAY_600}; font-size: 12px; border: none;")
        layout.addWidget(ts)

        # content area
        if self._item["item_type"] == "text":
            text = self._item["text_content"] or ""
            preview = text[:150] + ("..." if len(text) > 150 else "")
            content = QLabel(preview)
            content.setWordWrap(True)
            content.setStyleSheet(f"color: {GRAY_900}; font-size: 14px; border: none;")
            layout.addWidget(content, 1)
        else:
            pixmap = QPixmap()
            pixmap.loadFromData(self._item["image_blob"])
            scaled = pixmap.scaled(340, 160, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            img_label = QLabel()
            img_label.setPixmap(scaled)
            img_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            img_label.setStyleSheet("border: none;")
            layout.addWidget(img_label, 1)

        # bottom row: action buttons
        btn_layout = QHBoxLayout()
        btn_layout.setContentsMargins(0, 0, 0, 0)
        btn_layout.addStretch()

        pin_text = "取消置顶" if self._item["pinned"] else "置顶"
        pin_btn = QPushButton(pin_text)
        pin_btn.setFlat(True)
        pin_btn.setStyleSheet(f"color: {BLUE_500}; font-size: 12px; border: none; padding: 2px 6px;")
        pin_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        pin_btn.clicked.connect(self._on_pin)
        btn_layout.addWidget(pin_btn)

        del_btn = QPushButton("删除")
        del_btn.setFlat(True)
        del_btn.setStyleSheet(f"color: {RED_500}; font-size: 12px; border: none; padding: 2px 6px;")
        del_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        del_btn.clicked.connect(lambda: self.delete_requested.emit(self._item["id"]))
        btn_layout.addWidget(del_btn)

        layout.addLayout(btn_layout)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self._item)
        super().mousePressEvent(event)

    def enterEvent(self, event: QEvent):
        self.setStyleSheet(_card_style(self._item["pinned"]) + f"box-shadow: {CARD_SHADOW_HOVER};")

    def leaveEvent(self, event: QEvent):
        self.setStyleSheet(_card_style(self._item["pinned"]))

    def _on_pin(self):
        self._store.toggle_pin(self._item["id"])
        self.pin_toggled.emit(self._item["id"])



# ── Main Window ──────────────────────────────────────────

class MainWindow(QMainWindow):
    def __init__(self, store: ClipboardStore):
        super().__init__()
        self._store = store
        self._search = ""
        self.setWindowTitle("历史粘贴板")
        self.resize(420, 640)
        self.setMinimumSize(320, 400)
        self.setStyleSheet(f"background-color: #FFFFFF;")

        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(12, 12, 12, 0)
        root.setSpacing(8)

        # search bar
        self._search_input = QLineEdit()
        self._search_input.setPlaceholderText("搜索历史记录...")
        self._search_input.setFixedHeight(40)
        self._search_input.setStyleSheet(f"""
            QLineEdit {{
                border: 2px solid {BLUE_500};
                border-radius: 8px;
                padding: 0 12px;
                font-size: 14px;
                color: {GRAY_900};
            }}
            QLineEdit:focus {{
                border-color: {BLUE_500};
            }}
        """)
        self._search_input.textChanged.connect(self._on_search)
        root.addWidget(self._search_input)

        # scrollable card area
        self._scroll = QScrollArea()
        self._scroll.setWidgetResizable(True)
        self._scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._scroll.setStyleSheet("QScrollArea { border: none; }")
        self._card_container = QWidget()
        self._card_layout = QVBoxLayout(self._card_container)
        self._card_layout.setContentsMargins(0, 0, 0, 0)
        self._card_layout.setSpacing(8)
        self._card_layout.addStretch()
        self._scroll.setWidget(self._card_container)
        root.addWidget(self._scroll, 1)

        # status bar
        self._status = QStatusBar()
        self._status.setStyleSheet(f"background-color: #F5F5F5; color: {GRAY_600}; font-size: 12px;")
        self.setStatusBar(self._status)

        self._refresh_list()

    # ── public API ────────────────────────────────────────

    def refresh(self):
        self._refresh_list()

    def _on_search(self, text: str):
        self._search = text
        self._refresh_list()

    # ── internal ──────────────────────────────────────────

    def _refresh_list(self):
        # clear existing cards (keep the stretch)
        while self._card_layout.count() > 1:
            child = self._card_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        items = self._store.get_items(search=self._search)
        _log(f"_refresh_list: search='{self._search}', found {len(items)} items")
        for item in items:
            card = ClipboardCard(item, self._store)
            card.clicked.connect(self._on_card_click)
            card.pin_toggled.connect(lambda _: self._refresh_list())
            card.delete_requested.connect(self._on_delete)
            self._card_layout.insertWidget(self._card_layout.count() - 1, card)

        stats = self._store.get_stats()
        self._status.showMessage(f"共 {stats['total']} 条记录（文字 {stats['text_count']}，图片 {stats['image_count']}）")

    def _on_card_click(self, item: dict):
        """Copy item to clipboard, then paste to previous window."""
        from PySide6.QtWidgets import QApplication
        clipboard = QApplication.clipboard()

        if item["item_type"] == "text":
            clipboard.setText(item["text_content"])
        else:
            pixmap = QPixmap()
            pixmap.loadFromData(item["image_blob"])
            clipboard.setPixmap(pixmap)

        # briefly hide, then paste to the window that had focus before ours
        self.setVisible(False)
        QTimer.singleShot(150, self._do_paste)

    def _do_paste(self):
        import keyboard
        keyboard.press_and_release("ctrl+v")
        QTimer.singleShot(100, lambda: self.setVisible(True))

    def _on_delete(self, item_id: int):
        self._store.soft_delete(item_id)
        self._refresh_list()
