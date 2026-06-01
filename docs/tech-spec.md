# 技术规格说明

## 技术栈

| 层级 | 技术 | 版本要求 |
|------|------|---------|
| 语言 | Python | >= 3.10 |
| UI 框架 | PySide6 | >= 6.5 |
| 数据库 | SQLite（标准库 sqlite3） | >= 3.35 |
| 打包工具 | PyInstaller（可选） | >= 5.0 |

## 项目结构

```
d:\test\历史粘贴\
├── main.py                # 程序入口，串联所有模块
├── store.py               # 数据持久化层
├── monitor.py             # 剪贴板监听
├── main_window.py         # 主界面 UI
├── tray.py                # 系统托盘 + 全局热键
├── settings_dialog.py     # 设置弹窗
├── requirements.txt       # Python 依赖
├── CLAUDE.md              # AI 开发指引
├── docs/                  # 标准文档
└── dev-log/               # 开发日志
```

## 数据库设计

### 表：clipboard_items

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER PRIMARY KEY AUTOINCREMENT | 主键 |
| item_type | TEXT NOT NULL | 'text' 或 'image' |
| text_content | TEXT | 文字内容（item_type='text' 时） |
| image_blob | BLOB | 图片二进制 PNG 数据（item_type='image' 时） |
| created_at | TEXT NOT NULL | 创建时间，ISO 8601 格式 |
| pinned | INTEGER DEFAULT 0 | 是否置顶：0=否，1=是 |
| deleted | INTEGER DEFAULT 0 | 是否删除：0=否，1=是 |

### 表：config

| 字段 | 类型 | 说明 |
|------|------|------|
| key | TEXT PRIMARY KEY | 配置键 |
| value | TEXT NOT NULL | 配置值 |

默认配置项：
- `retention_days` = `3`

## 核心 API 说明

### store.py

```python
class ClipboardStore:
    def __init__(self, db_path: str = "clipboard.db")
    def add_item(self, item_type: str, text_content: str = None, image_blob: bytes = None) -> int
    def get_items(self, search: str = "", item_type: str = None) -> list[dict]
    def toggle_pin(self, item_id: int) -> bool
    def soft_delete(self, item_id: int)
    def cleanup_expired(self)
    def get_config(self, key: str) -> str
    def set_config(self, key: str, value: str)
    def get_stats(self) -> dict
```

### monitor.py

```python
class ClipboardMonitor:
    def __init__(self, store: ClipboardStore, interval_ms: int = 500)
    def start(self)
    def stop(self)
```

## 全局热键实现

使用 PySide6 的 `QHotkey` 库或 Windows API 注册 `Alt+V`，若库不可用则通过 `keyboard` 库或 `ctypes` 直接调用 `RegisterHotKey` API。

## 粘贴机制

1. 将选中内容写入系统剪贴板
2. 使用 `pyautogui.hotkey('ctrl', 'v')` 向当前活动窗口发送粘贴命令
3. 窗口保持打开
