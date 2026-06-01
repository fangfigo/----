# 分阶段执行步骤

## 总览

本项目采用 **6 阶段渐进式开发**，每个阶段独立可测，完成后再进入下一阶段。

---

## 阶段 0：项目初始化

**目标**：搭建项目骨架，建立开发规范

### 任务清单
1. 创建项目目录结构
2. 编写 docs/ 下四份标准文档
3. 创建 dev-log/ 并建立日志机制
4. 创建 requirements.txt
5. 编写 CLAUDE.md
6. 初始化 Python 虚拟环境并安装依赖

### 验收标准
- 所有目录和文件齐全
- `pip list` 确认 PySide6 已安装

---

## 阶段 1：数据层

**目标**：SQLite 数据库增删查改

### 文件
- `store.py`

### 实现要点
- `__init__(db_path)` — 自动建库建表
- `add_item(type, text, image_blob)` → item_id
- `get_items(search, type_filter)` → List[dict]（时间降序，置顶优先）
- `toggle_pin(item_id)` → 翻转 pinned 状态
- `soft_delete(item_id)` → 标记 deleted=1
- `cleanup_expired()` → 删除过期非置顶记录
- `get_config(key)` / `set_config(key, value)`
- `get_stats()` → 总记录数、文字数、图片数

### 验收标准
- 独立测试脚本跑通所有数据库操作
- 过期清理逻辑正确（以 created_at + retention_days 判断）

---

## 阶段 2：剪贴板监听

**目标**：后台自动记录复制内容

### 文件
- `monitor.py`

### 实现要点
- 后台 QThread，每 500ms 检查剪贴板
- 文字：`QApplication.clipboard().text()`
- 图片：`QApplication.clipboard().image()` → QImage → PNG bytes
- 去重：用 `hash()` 或直接比较上次内容
- 检测到新内容 → 调用 `store.add_item()`

### 验收标准
- 启动监听 → Ctrl+C 文字 → 数据库可见新记录
- Win+Shift+S 截图 → 数据库可见图片记录
- 连续复制相同内容 → 不产生重复记录

---

## 阶段 3：主界面

**目标**：卡片式历史列表 + 搜索

### 文件
- `main_window.py`

### 实现要点
- QWidget 主窗口 400×600
- 顶部 QLineEdit 搜索框（淡蓝边框）
- 中间 QScrollArea + QVBoxLayout 卡片列表
- 文字卡片 Widget：QLabel 时间 + QLabel 内容预览 + 置顶/删除按钮
- 图片卡片 Widget：QLabel 时间 + QLabel(QPixmap 缩略图) + 置顶/删除按钮
- 搜索框 textChanged → 调用 `store.get_items(search=...)` → 刷新列表
- 点击卡片 → 粘贴逻辑（先写回剪贴板，再模拟 Ctrl+V）
- 底部 QStatusBar 显示记录数

### 验收标准
- 用测试数据展示卡片列表
- 搜索过滤正常
- 置顶/删除按钮功能正常
- 点击卡片粘贴正常

---

## 阶段 4：系统托盘 + 全局热键

**目标**：后台运行体验完整

### 文件
- `tray.py`

### 实现要点
- QSystemTrayIcon + 自定义图标
- 右键菜单 QMenu（显示 / 设置 / 退出）
- 左键点击 → 切换主窗口显示/隐藏
- Alt+V 全局热键注册
  - 方案 A：`keyboard` 库
  - 方案 B：Windows `RegisterHotKey` API via ctypes
  - 方案 C：PySide6 原生方式
- 窗口关闭 → 最小化到托盘（不退出）

### 验收标准
- 运行后托盘图标可见
- Alt+V 能弹出/隐藏窗口
- 右键菜单三项正常
- 关闭窗口后程序仍在托盘运行
- 点击退出真正退出

---

## 阶段 5：设置弹窗

**目标**：存储期限可配置

### 文件
- `settings_dialog.py`

### 实现要点
- QDialog 弹窗
- QButtonGroup + 3 个 QRadioButton（1天/3天/5天）
- 读取当前配置，默认选中
- 保存按钮 → `store.set_config('retention_days', value)` → `store.cleanup_expired()`
- 取消按钮 → 关闭弹窗

### 验收标准
- 打开设置 → 显示当前配置
- 切换并保存 → 数据库配置更新
- 保存后过期记录被清理
- 取消关闭不保存

---

## 阶段 6：整合 + 收尾

**目标**：全部模块串联，整体测试

### 文件
- `main.py`
- 可能需要微调其他文件

### 实现要点
- 创建 QApplication
- 初始化 ClipboardStore
- 初始化 MainWindow
- 初始化 ClipboardMonitor 并启动
- 初始化 SystemTray
- 连接信号槽
- 进入事件循环 `app.exec()`

### 验收标准
- 完整流程：复制→查看→搜索→置顶→粘贴→删除→设置→清理
- 按 requirements.md 逐条验收
