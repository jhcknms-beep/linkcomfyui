# AI 生图桌面程序 — 设计文档

**日期**: 2026-05-23
**状态**: 已确认

## 概述

基于 PySide6 的桌面 GUI 程序，底层连接本地 ComfyUI（秋叶启动器部署），专注于批量生图和队列管理。

## 技术栈

| 项目 | 选择 |
|------|------|
| GUI 框架 | PySide6 (Qt for Python) |
| ComfyUI 通信 | REST API (aiohttp/requests) + WebSocket |
| 数据处理 | pandas (CSV/Excel 导入) |
| 打包分发 | PyInstaller |

## 架构

```
┌─────────────────────────────────────────────┐
│              PySide6 主窗口                   │
│  ┌──────────┐ ┌──────────┐ ┌─────────────┐  │
│  │ 提示词    │ │ 工作流    │ │ 队列监控     │  │
│  │ 管理面板  │ │ 选择面板  │ │ & 进度面板   │  │
│  └──────────┘ └──────────┘ └─────────────┘  │
│  ┌──────────────────────────────────────────┐ │
│  │           生成历史 & 日志面板             │ │
│  └──────────────────────────────────────────┘ │
│                    │                          │
│         ┌──────────┴──────────┐              │
│         │   队列引擎 (QThread) │              │
│         │  ┌────────────────┐ │              │
│         │  │ ComfyUI Client │ │              │
│         │  │ (REST + WS)    │ │              │
│         │  └────────────────┘ │              │
│         └─────────────────────┘              │
└─────────────────────────────────────────────┘
```

### 核心模块 (6 个)

| 模块 | 职责 |
|------|------|
| MainWindow | 主窗口框架，布局管理，菜单栏/工具栏/状态栏 |
| PromptPanel | 提示词输入、列表导入、CSV 导入 |
| WorkflowPanel | 工作流文件浏览、加载、参数预览 |
| QueuePanel | 生图队列列表，实时状态显示，任务操作 |
| QueueEngine | QThread 子类，管理任务队列，调用 ComfyUI API |
| ComfyUIClient | 封装 ComfyUI 通信（REST + WebSocket） |

## 模块详细设计

### 1. PromptPanel — 提示词管理

三种输入模式用 QTabWidget 切换：

**Tab 1: 手动输入**
- 正向 Prompt 文本框（多行，QTextEdit）
- 负面 Prompt 文本框（多行，QTextEdit）
- "添加到队列" 按钮，支持反复添加

**Tab 2: 文本列表导入**
- 多行文本粘贴区域
- 每行一个任务，支持格式: `正向prompt | 负面prompt`
- "全部导入队列" 按钮

**Tab 3: CSV/Excel 导入**
- "选择文件" 按钮 → QFileDialog
- 加载后 QTableWidget 预览前 10 行
- 列名映射下拉框：指定 prompt 列、负面词列、参数列
- "全部导入队列" 按钮

**共享参数区:**
- 图片尺寸：宽×高，下拉预设（512×512, 768×512, 512×768, 1024×1024）+ 自定义
- 生成数量：每个 prompt 生成几张
- 输出目录：QLineEdit + 浏览按钮
- 文件命名规则：下拉选择，支持 `{date}` `{index}` `{prompt前N字}` `{workflow}`

### 2. WorkflowPanel — 工作流管理

- 工作流目录在设置中配置，程序扫描 `.json` 文件
- 左侧 QListWidget 显示工作流名（去后缀）
- 选中后右侧显示节点摘要：
  - 解析 JSON 中的 `class_type`，识别 CheckpointLoader、KSampler、LoRA 等关键节点
  - 树形展示或简洁列表
- 参数暴露：识别节点名中的特殊前缀标记，暴露为可调参数
- 第一版不做可视化编辑，工作流在 ComfyUI 原生界面维护

### 3. QueuePanel — 队列面板

- QTableWidget 展示任务列表
- 列：序号、Prompt 摘要（截断前 40 字）、工作流、状态、进度条、耗时
- 状态枚举：排队中 / 进行中 / 已完成 / 失败
- 右键菜单：重试、移除、上移/下移、复制 prompt
- 底部汇总标签：完成数/总数、失败数
- 双击已完成任务可打开图片所在目录

### 4. QueueEngine — 队列引擎 (QThread)

- 任务队列：FIFO 顺序执行
- TaskItem 数据结构：
  - prompt (str)
  - negative_prompt (str)
  - workflow_path (str)
  - parameter_overrides (dict)
  - output_dir (str)
  - filename_pattern (str)
  - image_count (int)
  - image_size (tuple)
- 执行流程：
  1. 加载工作流 JSON
  2. 注入 prompt 到对应节点（查找 CLIPTextEncode 节点）
  3. 注入参数覆盖值
  4. POST /api/prompt 提交
  5. WebSocket 监听进度，emit 信号更新 UI
  6. 完成后通过 /api/history 获取结果
  7. 按命名规则保存图片
- 默认单任务执行（ComfyUI 自身排队）
- 队列持久化：退出时保存未完成任务到 JSON，下次启动恢复

### 5. ComfyUIClient — 通信层

独立模块，与 UI 解耦，可单独测试。

| 方法 | 说明 |
|------|------|
| `check_connection()` | GET /api/system_stats 验证 ComfyUI 是否在线 |
| `submit_prompt(workflow_json)` | POST /api/prompt，返回 prompt_id |
| `watch_progress(prompt_id, callback)` | WebSocket 连接 ws://{host}/ws，解析进度消息，回调通知 |
| `fetch_result(prompt_id)` | GET /api/history/{prompt_id}，获取图片及文件名 |
| `download_image(filename, output_path)` | GET /view?filename=... 下载到本地 |

异常处理：
- 连接失败 → 通过信号通知 UI 展示错误
- 超时 → 可配置超时时间（默认 300s）
- 提交前校验工作流 JSON 必要节点

### 6. MainWindow — 主窗口布局

```
┌──────────────────────────────────────────────┐
│  菜单栏: 文件 | 设置 | 帮助                      │
├──────────────────────────────────────────────┤
│  工具栏: [▶开始] [⏸暂停] [清空已完成] [⚙设置]    │
├─────────────┬────────────────────────────────┤
│  左侧面板    │         右侧主区域               │
│  (240px)    │ ┌────────────────────────────┐ │
│  工作流列表  │ │  PromptPanel (Tab 切换)     │ │
│             │ │  共享参数区                 │ │
│             │ │  [添加到队列]               │ │
│             │ └────────────────────────────┘ │
│             │ ┌────────────────────────────┐ │
│             │ │  QueuePanel 队列表格        │ │
│             │ └────────────────────────────┘ │
│             │ ┌────────────────────────────┐ │
│             │ │  日志面板 (QPlainTextEdit)  │ │
│             │ └────────────────────────────┘ │
├─────────────┴────────────────────────────────┤
│  状态栏: ComfyUI ●已连接 | 队列: 3/10 | 完成: 5 │
└──────────────────────────────────────────────┘
```

- QSplitter 支持拖拽调整面板大小
- 默认窗口 1280×800，启动居中
- QSS 样式表美化，暗色主题默认，支持切换到亮色

## 项目目录结构

```
comfyui_desktop/
├── main.py                  # 入口
├── requirements.txt
├── src/
│   ├── __init__.py
│   ├── ui/
│   │   ├── __init__.py
│   │   ├── main_window.py   # MainWindow
│   │   ├── prompt_panel.py  # PromptPanel
│   │   ├── workflow_panel.py# WorkflowPanel
│   │   ├── queue_panel.py   # QueuePanel
│   │   └── styles.py        # QSS 主题样式
│   ├── engine/
│   │   ├── __init__.py
│   │   ├── queue_engine.py  # QueueEngine (QThread)
│   │   ├── task_item.py     # TaskItem 数据结构
│   │   └── comfyui_client.py# ComfyUIClient
│   └── utils/
│       ├── __init__.py
│       ├── config.py        # 配置管理 (QSettings)
│       └── parser.py        # CSV/Excel 解析
└── assets/
    └── icon.png
```

## 非功能需求

- **性能**: UI 不因队列任务阻塞（QThread 保证）
- **可靠性**: 任务失败自动重试（可配置次数），队列持久化防丢失
- **可用性**: 所有操作具有明确反馈，错误信息清晰指向问题
- **兼容性**: 目标 Windows 10/11，Python 3.10+

## 不在范围内的

- 第一版不包含工作流可视化编辑
- 不包含内置图库/图片浏览器的复杂功能
- 不包含多实例 ComfyUI 负载均衡
- 不包含 Web 界面
