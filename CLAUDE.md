# CLAUDE.md — 历史粘贴板项目开发指引

## 项目简介

这是一个 Windows 剪贴板历史管理工具，运行在系统托盘，自动记录用户复制的文字和图片，支持历史回溯、搜索和再次粘贴。

## 标准文档路径

在开始任何开发工作前，请阅读以下文档：

| 文档 | 路径 | 说明 |
|------|------|------|
| 需求规格 | [docs/requirements.md](docs/requirements.md) | 功能和产品需求 |
| 技术规格 | [docs/tech-spec.md](docs/tech-spec.md) | 技术栈、数据库设计、API |
| UI 设计 | [docs/design-spec.md](docs/design-spec.md) | 配色、布局、组件规范 |
| 执行步骤 | [docs/implementation.md](docs/implementation.md) | 分阶段任务清单和验收标准 |

## 开发日志

每次开发会话结束后，更新 [dev-log/](dev-log/) 目录下的当日日志文件（格式：`YYYY-MM-DD.md`），记录：
- 完成事项（时间 + 内容 + 所属阶段）
- 待办事项
- 备注/阻塞项

## 开发原则

1. **分阶段推进**：严格按照 `docs/implementation.md` 中定义的 6 个阶段执行，一个阶段完成验收后再进入下一阶段
2. **每阶段独立可测**：每个模块完成后必须独立验证，不依赖后续模块
3. **安全第一**：不引入外部不可信依赖，不硬编码敏感信息
4. **简洁至上**：代码力求简洁，不过度设计，不做当前阶段不需要的事

## 技术概要

- **语言**：Python 3.10+
- **UI**：PySide6
- **数据库**：SQLite（python 标准库 sqlite3）
- **热键**：keyboard 库或 Windows API
- **粘贴模拟**：pyautogui

## 当前状态

- 阶段 0 进行中（项目初始化）
- 下一任务：初始化虚拟环境并安装依赖
