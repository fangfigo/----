from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QSpinBox,
    QPushButton, QFrame,
)
from PySide6.QtCore import Qt
from store import ClipboardStore

BLUE_500 = "#2196F3"
GRAY_900 = "#212121"
GRAY_600 = "#757575"


class SettingsDialog(QDialog):
    def __init__(self, store: ClipboardStore, parent=None):
        super().__init__(parent)
        self._store = store
        self.setWindowTitle("设置")
        self.setFixedSize(320, 220)
        self.setStyleSheet(f"background-color: #FFFFFF; color: {GRAY_900}; font-size: 14px;")
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        # title
        title = QLabel("存储期限")
        title.setStyleSheet(f"font-size: 16px; font-weight: bold; color: {GRAY_900};")
        layout.addWidget(title)

        hint = QLabel("超过期限的非置顶记录将自动清理")
        hint.setStyleSheet(f"color: {GRAY_600}; font-size: 12px;")
        layout.addWidget(hint)

        # day input
        current = int(self._store.get_config("retention_days") or 3)

        input_row = QHBoxLayout()
        input_label = QLabel("保留天数：")
        input_label.setStyleSheet(f"color: {GRAY_900}; font-size: 14px;")
        input_row.addWidget(input_label)

        self._days_input = QSpinBox()
        self._days_input.setMinimum(1)
        self._days_input.setMaximum(365)
        self._days_input.setValue(current)
        self._days_input.setFixedWidth(80)
        self._days_input.setStyleSheet(f"""
            QSpinBox {{
                border: 2px solid {BLUE_500};
                border-radius: 4px;
                padding: 4px 8px;
                font-size: 14px;
                color: {GRAY_900};
            }}
            QSpinBox:focus {{
                border-color: {BLUE_500};
            }}
        """)
        input_row.addWidget(self._days_input)

        unit_label = QLabel("天")
        unit_label.setStyleSheet(f"color: {GRAY_900}; font-size: 14px;")
        input_row.addWidget(unit_label)
        input_row.addStretch()
        layout.addLayout(input_row)

        # separator
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setStyleSheet("color: #E0E0E0;")
        layout.addWidget(line)

        # buttons
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        cancel = QPushButton("取消")
        cancel.setFlat(True)
        cancel.setStyleSheet(f"color: {GRAY_600}; font-size: 14px; padding: 6px 16px;")
        cancel.clicked.connect(self.reject)
        btn_layout.addWidget(cancel)

        save = QPushButton("保存")
        save.setStyleSheet(f"""
            QPushButton {{
                background-color: {BLUE_500};
                color: white;
                border-radius: 4px;
                font-size: 14px;
                padding: 6px 20px;
            }}
            QPushButton:hover {{
                background-color: #1976D2;
            }}
        """)
        save.clicked.connect(self._on_save)
        btn_layout.addWidget(save)

        layout.addLayout(btn_layout)

    def _on_save(self):
        self._store.set_config("retention_days", str(self._days_input.value()))
        self._store.cleanup_expired()
        self.accept()
