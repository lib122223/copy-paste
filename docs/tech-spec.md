# 技术规格文档

## 技术栈

| 层级 | 选型 | 版本 | 说明 |
|------|------|------|------|
| 语言 | Python | 3.11+ | 系统已安装 |
| UI 框架 | PySide6 | >=6.5 | Qt for Python，LGPL 许可 |
| 数据库 | SQLite | 内置 | Python 标准库自带 sqlite3 |
| 全局热键 | keyboard | >=0.13 | 监听全局键盘事件 |
| 前台窗口 | pywin32 | >=306 | Windows API 封装 |
| 打包 | PyInstaller | >=6.0 | 打包为单文件 .exe |

## 架构概览

```
┌─────────────────────────────┐
│        MainWindow           │  ← PySide6 UI 主窗口
├─────────────────────────────┤
│  SearchBar  │  HistoryList  │  ← 搜索 + 卡片列表
│             │  (Card[])     │
├─────────────────────────────┤
│     ClipboardMonitor        │  ← 后台轮询剪贴板
├─────────────────────────────┤
│       Storage (SQLite)      │  ← 数据持久化
└─────────────────────────────┘
      │
      ▼
┌──────────────────┐
│  SystemTray      │  ← 托盘图标 + 菜单
│  GlobalHotkey    │  ← Ctrl+Shift+V
└──────────────────┘
```

## 数据库设计

### 表：clipboard_history

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER PK | 自增主键 |
| type | TEXT | 'text' 或 'image' |
| content | TEXT (可空) | 文字内容 |
| image_path | TEXT (可空) | 图片文件路径 |
| pinned | INTEGER | 0=否, 1=是 |
| created_at | DATETIME | 创建时间 |
| source_app | TEXT (可空) | 来源应用名 |

### 表：settings

| 字段 | 类型 | 说明 |
|------|------|------|
| key | TEXT PK | 设置键 |
| value | TEXT | 设置值 |

### 默认设置

| 键 | 默认值 | 说明 |
|------|------|------|
| retention_days | 3 | 保留天数 |
| blacklist | [] (JSON) | 黑名单应用列表 |

## 关键实现细节

### 剪贴板监听
- 使用 `QTimer` 每 500ms 检查 `QClipboard` 内容
- 文字：取 `clipboard.text()`，与上次记录做比对去重
- 图片：取 `clipboard.image()`，保存为 PNG 到 `data/images/`，路径入库
- 去重逻辑：连续两次内容相同则跳过，避免重复记录

### 全局热键
- 使用 `keyboard` 库注册 `Ctrl+Shift+V`
- 在主线程中通过 Qt signal 通知窗口显示

### 过期清理
- 应用启动时执行一次清理
- 之后每 10 分钟检查一次
- 清理条件：`created_at < now - retention_days AND pinned = 0`

### 应用黑名单
- 通过 `pywin32` 获取当前前台窗口进程名
- 与黑名单比对，匹配则跳过本次记录

## 数据目录结构

```
data/
├── clipboard.db          # SQLite 数据库
└── images/               # 图片文件存储
    └── {uuid}.png        # 以 UUID 命名的图片文件
```

