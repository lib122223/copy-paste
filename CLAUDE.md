# ClipMemo — 剪贴板历史管理器

基于 Python + PySide6 的 Windows 桌面应用，自动记录复制内容（文字 & 图片），支持搜索、置顶、删除，保留时长可配置。

---

## 命令

- `venv\Scripts\activate` — 激活虚拟环境
- `python -m src.main` — 启动应用
- `python -m pytest tests/ -v` — 运行所有测试
- `python -m pytest tests/test_storage.py -v` — 运行单个测试文件
- `pyinstaller ClipMemo.spec` — 打包为单文件 .exe

---

## 架构

```
src/
├── main.py                 # 入口：初始化 DB → 启动监听 → 创建 UI
├── storage.py              # SQLite 数据层，所有 CRUD 操作
├── clipboard_monitor.py    # 后台线程轮询剪贴板变化
└── ui/
    └── main_window.py      # 主窗口 + 搜索 + 卡片列表
docs/                       # 规范文件（开发前先读）
dev-logs/                   # 每日开发日志
tests/                      # 单元测试
data/                       # SQLite 数据库 + 图片文件
```

核心数据流：剪贴板变化 → ClipboardMonitor(后台线程) → Storage.insert() → Signal → MainWindow 刷新列表

---

## 标准文件索引

| 文件 | 路径 | 说明 |
|------|------|------|
| 需求规格 | [docs/requirements.md](docs/requirements.md) | 产品需求定义，所有功能非功能需求 |
| 技术规格 | [docs/tech-spec.md](docs/tech-spec.md) | 技术选型、架构、数据库设计、关键实现细节 |
| UI 设计规范 | [docs/design-spec.md](docs/design-spec.md) | 色彩、字体、布局、交互规范 |
| 开发执行计划 | [docs/dev-plan.md](docs/dev-plan.md) | 分阶段执行计划、里程碑、验证标准 |

---

## 工作约定

1. **分阶段开发**：严格按 dev-plan.md 的 7 个阶段顺序执行，每阶段完成并验证后再进入下一阶段
2. **逐项确认**：每个阶段开始前先与用户确认目标，完成后汇报结果并请求验证
3. **不要过度设计**：只实现当前阶段需要的功能，不为未来阶段预留代码
4. **先读标准文件**：每次开发前先阅读 docs/ 下对应的规范文件
5. **开发日志**：每天开始工作时在 dev-logs/ 创建当日日志（格式：YYYY-MM-DD.md），记录完成事项和待办

---

## 开发日志规范

- 位置：`dev-logs/YYYY-MM-DD.md`
- 每天首次工作时创建当日日志
- 内容格式：
  ```markdown
  # 开发日志 — YYYY-MM-DD

  ## 今日完成
  - [x] 事项1
  - [x] 事项2

  ## 待办事项
  - [ ] 待办1
  - [ ] 待办2

  ## 备注
  遇到的问题、决策说明等
  ```

---

## 测试

- 使用 pytest，测试文件放在 `tests/` 目录
- 测试数据库自动使用 `:memory:` 模式，不污染正式数据
- 新增 storage.py 方法必须同步补充测试

## 注意

- PySide6 只能在主线程操作 UI，后台线程通过 `Signal` 与主线程通信
- `keyboard` 库监听全局热键需管理员权限运行
- PyInstaller 打包时 `src/` 模块路径需在 `.spec` 中显式声明
- 剪贴板图片保存到 `data/images/`，数据库只存相对路径

---

## 技术栈

- Python 3.11+
- PySide6 (Qt GUI)
- SQLite (数据存储)
- keyboard (全局热键)
- pywin32 (Windows API)
- PyInstaller (打包)
