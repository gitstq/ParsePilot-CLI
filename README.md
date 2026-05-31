<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9+-blue.svg" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="MIT License">
  <img src="https://img.shields.io/badge/Dependencies-Zero-success.svg" alt="Zero Dependencies">
  <img src="https://img.shields.io/badge/Formats-30%2B-orange.svg" alt="30+ Formats">
</p>

<h1 align="center">🧭 ParsePilot-CLI</h1>

<p align="center">
  <strong>轻量级终端文件智能解析引擎</strong><br>
  <strong>Lightweight Terminal File Intelligent Parsing Engine</strong>
</p>

<p align="center">
  <a href="#zh-cn">简体中文</a> ·
  <a href="#zh-tw">繁體中文</a> ·
  <a href="#en">English</a>
</p>

---

<a name="zh-cn"></a>

<details open>
<summary><h2>🇨🇳 简体中文</h2></summary>

## 🎉 项目介绍

**ParsePilot-CLI** 是一款专为开发者打造的**轻量级终端文件智能解析引擎**。它完全基于 **Python 标准库**构建，**零外部依赖**，开箱即用。

无论你面对的是 JSON、YAML、TOML 等**结构化数据**，还是 CSV、日志、.env 等**配置与文本文件**，甚至是 **30+ 种编程语言的源代码**，ParsePilot-CLI 都能自动识别文件格式与编码，并以结构化的方式呈现解析结果。

```
┌─────────────────────────────────────────────────────────┐
│                    ParsePilot-CLI                        │
│                                                         │
│   📄 输入文件  ──▶  🔍 智能检测  ──▶  📊 结构化输出      │
│                  · 格式识别        · JSON                │
│                  · 编码检测        · YAML                │
│                  · Magic Bytes     · Table / Tree        │
│                                   · Text                │
└─────────────────────────────────────────────────────────┘
```

### 典型应用场景

- 🔧 **日常开发**：快速查看配置文件内容（JSON / YAML / TOML / INI / .env）
- 📊 **数据分析**：批量解析 CSV / TSV / JSONL 数据文件
- 🔎 **日志排查**：在日志文件中搜索关键词，高亮匹配结果
- 🏗️ **项目审计**：统计项目目录中文件格式分布、编码情况
- 📂 **文件迁移**：检测目录中所有文件的格式与编码信息

---

## ✨ 核心特性

| 特性 | 说明 |
|:---|:---|
| 🚫 **零外部依赖** | 完全基于 Python 标准库，`pip install` 后即可使用 |
| 📂 **30+ 文件格式** | JSON, JSONL, YAML, TOML, XML, CSV, TSV, PSV, INI, HTML, Markdown, 纯文本, 日志, .env, 键值对, Java Properties, 30+ 种编程语言源码 |
| 🔍 **自动编码检测** | 支持 UTF-8, GBK, GB2312, GB18030, Big5, Shift-JIS, EUC-JP, ISO-8859-1, Windows-1252 等主流编码 |
| 🧬 **双重格式识别** | 扩展名映射 + Magic Bytes（文件签名）双重检测机制 |
| 🎛️ **7 大子命令** | `parse` · `detect` · `batch` · `stats` · `search` · `serve` · `list` |
| 📋 **5 种输出格式** | JSON, YAML, Table, Tree, Text |
| 🖥️ **TUI 交互仪表盘** | 终端内交互式浏览已解析文件 |
| 📦 **批量处理** | 支持递归目录扫描、文件过滤、并行解析 |
| 🎨 **彩色终端输出** | 自动检测终端能力，支持彩色高亮与格式化 |
| ⚡ **高性能** | 纯 Python 实现，启动迅速，内存占用低 |

---

## 🚀 快速开始

### 安装

```bash
# 从 PyPI 安装（推荐）
pip install parsepilot-cli

# 从源码安装
git clone https://github.com/your-org/parsepilot-cli.git
cd parsepilot-cli
pip install .
```

> **要求**：Python 3.9 及以上版本。无需安装任何第三方依赖。

### 基本使用

```bash
# 查看帮助信息
parsepilot --help

# 查看版本
parsepilot -V

# 解析一个 JSON 文件
parsepilot parse config.json

# 以表格形式输出 YAML
parsepilot parse data.yaml -f table

# 检测未知文件的格式与编码
parsepilot detect mystery_file

# 列出所有支持的文件格式
parsepilot list
```

### 一分钟上手

```bash
# 1️⃣ 解析配置文件
parsepilot parse .env -f table

# 2️⃣ 批量扫描当前目录
parsepilot batch ./ -r --ext .json .yaml .toml

# 3️⃣ 在日志中搜索错误
parsepilot search "ERROR" ./logs/ -r

# 4️⃣ 查看项目文件统计
parsepilot stats ./src/ -r

# 5️⃣ 打开 TUI 交互仪表盘
parsepilot serve ./config/
```

---

## 📖 详细使用指南

### `parse` — 解析文件

解析指定文件并以结构化格式输出内容。

```bash
# 基本用法
parsepilot parse <文件路径>

# 指定输出格式
parsepilot parse config.json -f json
parsepilot parse config.json -f yaml
parsepilot parse config.json -f table
parsepilot parse config.json -f tree
parsepilot parse config.json -f text

# 指定编码（默认自动检测）
parsepilot parse data_gbk.txt -e gbk

# 强制指定文件格式类型
parsepilot parse no_extension_file -t json

# 精简输出（省略元数据）
parsepilot parse config.json -c

# 禁用彩色输出
parsepilot parse config.json --no-color
```

**可用参数：**

| 参数 | 缩写 | 说明 | 默认值 |
|:---|:---|:---|:---|
| `--format` | `-f` | 输出格式：`json` / `yaml` / `table` / `tree` / `text` | `text` |
| `--encoding` | `-e` | 字符编码 | `auto`（自动检测） |
| `--type` | `-t` | 强制指定文件格式类型 | 自动检测 |
| `--compact` | `-c` | 精简输出，省略元数据 | `false` |
| `--no-color` | | 禁用彩色输出 | `false` |

---

### `detect` — 检测文件格式与编码

智能检测文件的格式类型、字符编码等元信息。

```bash
# 基本检测（简洁输出）
parsepilot detect config.json
# 输出示例：json    utf-8    1.2 KB    config.json

# 详细检测模式
parsepilot detect unknown_file -v
# 输出示例：
# File:       unknown_file
# Format:     properties
# Encoding:   gbk
# Size:       4.5 KB
# Extension:  (none)
# Extensions: .properties
# Magic Bytes: 23 50 52 4f 50 ...
# ASCII:      #PRO...
```

**可用参数：**

| 参数 | 缩写 | 说明 | 默认值 |
|:---|:---|:---|:---|
| `--verbose` | `-v` | 显示详细检测信息 | `false` |

---

### `batch` — 批量解析

批量解析多个文件或整个目录，支持递归扫描。

```bash
# 批量解析多个文件
parsepilot batch config.json data.yaml settings.toml

# 递归扫描目录
parsepilot batch ./config/ -r

# 指定输出格式
parsepilot batch ./config/ -r -f json

# 限制递归深度
parsepilot batch ./ -r -d 3

# 仅处理特定扩展名的文件
parsepilot batch ./src/ -r --ext .json .yaml .toml

# 排除特定目录
parsepilot batch ./ -r --exclude node_modules .git __pycache__

# 限制处理文件数量
parsepilot batch ./ -r --limit 100
```

**可用参数：**

| 参数 | 缩写 | 说明 | 默认值 |
|:---|:---|:---|:---|
| `--recursive` | `-r` | 递归扫描子目录 | `false` |
| `--depth` | `-d` | 最大递归深度 | `10` |
| `--format` | `-f` | 输出格式：`json` / `yaml` / `table` / `tree` / `text` | `table` |
| `--encoding` | `-e` | 字符编码 | `auto` |
| `--exclude` | | 排除的目录名 | 无 |
| `--ext` | | 仅处理指定扩展名 | 全部 |
| `--limit` | | 最大处理文件数 | `1000` |

---

### `stats` — 文件统计

对文件或目录进行统计分析，展示格式分布、编码分布等信息。

```bash
# 统计单个目录
parsepilot stats ./src/

# 递归统计
parsepilot stats ./project/ -r

# 以表格形式输出
parsepilot stats ./src/ -r -f table

# 以 JSON 形式输出（便于程序处理）
parsepilot stats ./src/ -r -f json

# 指定高频词数量
parsepilot stats ./README.md --top-words 20
```

**可用参数：**

| 参数 | 缩写 | 说明 | 默认值 |
|:---|:---|:---|:---|
| `--recursive` | `-r` | 递归扫描子目录 | `false` |
| `--format` | `-f` | 输出格式：`json` / `yaml` / `table` / `text` | `text` |
| `--top-words` | | 显示高频词数量 | `10` |

**输出示例：**

```
File Statistics
  Total Files:     156
  Total Size:      2.3 MB
  Total Lines:     18,432
  Processing Time: 0.12s
  Errors:          0

Format Distribution:
         json:   42 ( 26.9%) #############
         yaml:   28 ( 17.9%) #########
          csv:   15 (  9.6%) #####
         toml:   12 (  7.7%) ####
         text:   59 ( 37.8%) ##################
```

---

### `search` — 搜索与过滤

在文件中搜索文本模式，支持正则表达式，匹配结果高亮显示。

```bash
# 基本文本搜索
parsepilot search "ERROR" ./logs/

# 递归搜索
parsepilot search "TODO" ./src/ -r

# 使用正则表达式
parsepilot search "error|warning|critical" ./logs/ --regex

# 区分大小写
parsepilot search "Error" ./logs/ --case-sensitive

# 限定搜索文件类型
parsepilot search "import" ./src/ -r --ext .py

# 限制每个文件的匹配结果数
parsepilot search "config" ./ -r -m 10
```

**可用参数：**

| 参数 | 缩写 | 说明 | 默认值 |
|:---|:---|:---|:---|
| `--recursive` | `-r` | 递归扫描子目录 | `false` |
| `--regex` | | 使用正则表达式 | `false` |
| `--ignore-case` | `-i` | 忽略大小写 | `true` |
| `--case-sensitive` | | 区分大小写 | `false` |
| `--max-results` | `-m` | 每个文件最大匹配数 | `50` |
| `--ext` | | 仅搜索指定扩展名 | 全部 |

---

### `serve` — TUI 交互式仪表盘

在终端中打开交互式仪表盘，可视化浏览已解析的文件。

```bash
# 浏览指定目录
parsepilot serve ./config/

# 递归浏览
parsepilot serve ./project/ -r

# 浏览多个路径
parsepilot serve ./src/ ./config/ ./data/
```

> **提示**：在交互模式下按 `Ctrl+C` 可退出仪表盘。非交互终端（如管道输出）会自动降级为静态仪表盘。

**可用参数：**

| 参数 | 缩写 | 说明 | 默认值 |
|:---|:---|:---|:---|
| `--recursive` | `-r` | 递归扫描子目录 | `false` |

---

### `list` — 列出支持的格式

查看 ParsePilot-CLI 支持的所有文件格式及其对应扩展名。

```bash
# 以表格形式列出
parsepilot list

# 以 JSON 形式列出
parsepilot list -f json

# 以 YAML 形式列出
parsepilot list -f yaml
```

**可用参数：**

| 参数 | 缩写 | 说明 | 默认值 |
|:---|:---|:---|:---|
| `--format` | `-f` | 输出格式：`json` / `yaml` / `table` / `text` | `table` |

---

## 💡 设计思路与迭代规划

### 设计理念

ParsePilot-CLI 的核心设计哲学是 **「简单即力量」**：

1. **零依赖原则** — 完全依赖 Python 标准库，避免引入第三方包带来的版本冲突与安全风险
2. **约定优于配置** — 自动检测文件格式与编码，大多数情况下无需手动指定参数
3. **渐进式复杂度** — 简单场景一行命令搞定，复杂场景提供丰富的参数组合
4. **管道友好** — 所有子命令的输出均可通过管道传递给其他工具处理

### 架构概览

```
parsepilot_cli/
├── cli.py              # CLI 入口，argparse 命令解析
├── config.py           # 配置管理
├── core/
│   ├── detector.py     # 文件格式检测（扩展名 + Magic Bytes）
│   ├── encoder.py      # 字符编码自动检测
│   ├── parser.py       # 统一解析引擎 + 注册器
│   ├── converter.py    # 输出格式转换器
│   ├── stats.py        # 统计分析引擎
│   └── parsers/       # 各格式解析器（可插拔注册）
│       ├── json_parser.py
│       ├── yaml_parser.py
│       ├── toml_parser.py
│       ├── xml_parser.py
│       ├── csv_parser.py
│       ├── ini_parser.py
│       ├── html_parser.py
│       ├── markdown_parser.py
│       ├── text_parser.py
│       ├── log_parser.py
│       ├── env_parser.py
│       ├── kv_parser.py
│       └── properties_parser.py
├── tui/
│   └── dashboard.py    # TUI 交互式仪表盘
└── utils/
    ├── colors.py       # 终端彩色输出
    └── formatting.py   # 格式化工具（表格、树形、YAML 等）
```

### 迭代规划

- [x] **v1.0** — 核心解析引擎，支持 13 种格式解析器
- [x] **v1.0** — 自动编码检测（BOM + UTF-8 + CJK 频率分析）
- [x] **v1.0** — 7 大子命令与 5 种输出格式
- [x] **v1.0** — TUI 交互式仪表盘
- [ ] **v1.1** — 增量解析模式（监听文件变更，实时更新）
- [ ] **v1.2** — 插件系统（支持自定义解析器动态加载）
- [ ] **v1.3** — 输出到文件（`-o` 参数支持写入文件）
- [ ] **v2.0** — JSON Schema / JSONPath 查询支持
- [ ] **v2.0** — 文件差异对比（diff 模式）

---

## 📦 安装与部署

### 环境要求

- **Python** >= 3.9
- **操作系统**：Linux / macOS / Windows（跨平台）
- **终端**：支持 ANSI 转义码的终端（彩色输出）

### 安装方式

```bash
# 方式一：从 PyPI 安装（推荐）
pip install parsepilot-cli

# 方式二：从源码安装
git clone https://github.com/your-org/parsepilot-cli.git
cd parsepilot-cli
pip install .

# 方式三：开发模式安装（贡献代码时使用）
git clone https://github.com/your-org/parsepilot-cli.git
cd parsepilot-cli
pip install -e .
```

### 验证安装

```bash
parsepilot -V
# 输出：parsepilot 1.0.0

parsepilot list
# 应显示所有支持的文件格式列表
```

---

## 🤝 贡献指南

我们欢迎并感谢所有形式的贡献！无论是提交 Bug 报告、改进文档，还是贡献代码。

### 开发流程

```bash
# 1. Fork 并克隆仓库
git clone https://github.com/your-username/parsepilot-cli.git
cd parsepilot-cli

# 2. 安装开发模式
pip install -e .

# 3. 运行测试
python -m pytest tests/

# 4. 创建功能分支并开发
git checkout -b feature/my-new-feature

# 5. 提交代码
git commit -m "feat: add my new feature"

# 6. 推送并创建 Pull Request
git push origin feature/my-new-feature
```

### 添加新解析器

```python
# 在 parsepilot_cli/core/parsers/ 下创建新文件，例如 myformat_parser.py
from parsepilot_cli.core.parser import BaseParser, register_parser

@register_parser("myformat", [".myf", ".myfmt"])
class MyFormatParser(BaseParser):
    def parse(self, content: str) -> dict:
        # 在此实现解析逻辑
        return {"data": parsed_data}
```

### 代码规范

- 遵循 **PEP 8** 编码规范
- 使用**类型注解**（Type Annotations）
- 编写**英文文档字符串**（Docstrings）
- **保持零外部依赖**原则

### 提交 Pull Request

1. Fork 本仓库
2. 创建功能分支（`feature/xxx` 或 `fix/xxx`）
3. 进行修改并编写测试
4. 确保所有测试通过
5. 提交 Pull Request

---

## 📄 开源协议

本项目基于 **[MIT License](LICENSE)** 开源。

```
MIT License

Copyright (c) 2024 ParsePilot Team

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software...
```

</details>

---

<a name="zh-tw"></a>

<details>
<summary><h2>🇹🇼 繁體中文</h2></summary>

## 🎉 專案介紹

**ParsePilot-CLI** 是一款專為開發者打造的**輕量級終端檔案智慧解析引擎**。它完全基於 **Python 標準庫**建構，**零外部依賴**，安裝即可使用。

無論你面對的是 JSON、YAML、TOML 等**結構化資料**，還是 CSV、日誌、.env 等**設定與文字檔案**，甚至是 **30+ 種程式語言的原始碼**，ParsePilot-CLI 都能自動識別檔案格式與編碼，並以結構化的方式呈現解析結果。

```
┌─────────────────────────────────────────────────────────┐
│                    ParsePilot-CLI                        │
│                                                         │
│   📄 輸入檔案  ──▶  🔍 智慧偵測  ──▶  📊 結構化輸出      │
│                  · 格式識別        · JSON                │
│                  · 編碼偵測        · YAML                │
│                  · Magic Bytes     · Table / Tree        │
│                                   · Text                │
└─────────────────────────────────────────────────────────┘
```

### 典型應用場景

- 🔧 **日常開發**：快速檢視設定檔內容（JSON / YAML / TOML / INI / .env）
- 📊 **資料分析**：批次解析 CSV / TSV / JSONL 資料檔案
- 🔎 **日誌排查**：在日誌檔案中搜尋關鍵字，高亮顯示匹配結果
- 🏗️ **專案稽核**：統計專案目錄中檔案格式分佈、編碼情況
- 📂 **檔案遷移**：偵測目錄中所有檔案的格式與編碼資訊

---

## ✨ 核心特性

| 特性 | 說明 |
|:---|:---|
| 🚫 **零外部依賴** | 完全基於 Python 標準庫，`pip install` 後即可使用 |
| 📂 **30+ 檔案格式** | JSON, JSONL, YAML, TOML, XML, CSV, TSV, PSV, INI, HTML, Markdown, 純文字, 日誌, .env, 鍵值對, Java Properties, 30+ 種程式語言原始碼 |
| 🔍 **自動編碼偵測** | 支援 UTF-8, GBK, GB2312, GB18030, Big5, Shift-JIS, EUC-JP, ISO-8859-1, Windows-1252 等主流編碼 |
| 🧬 **雙重格式識別** | 副檔名對應 + Magic Bytes（檔案簽名）雙重偵測機制 |
| 🎛️ **7 大子命令** | `parse` · `detect` · `batch` · `stats` · `search` · `serve` · `list` |
| 📋 **5 種輸出格式** | JSON, YAML, Table, Tree, Text |
| 🖥️ **TUI 互動儀表板** | 終端內互動式瀏覽已解析檔案 |
| 📦 **批次處理** | 支援遞迴目錄掃描、檔案過濾、批次解析 |
| 🎨 **彩色終端輸出** | 自動偵測終端能力，支援彩色高亮與格式化 |
| ⚡ **高效能** | 純 Python 實作，啟動迅速，記憶體佔用低 |

---

## 🚀 快速開始

### 安裝

```bash
# 從 PyPI 安裝（推薦）
pip install parsepilot-cli

# 從原始碼安裝
git clone https://github.com/your-org/parsepilot-cli.git
cd parsepilot-cli
pip install .
```

> **需求**：Python 3.9 及以上版本。無需安裝任何第三方依賴。

### 基本使用

```bash
# 檢視說明資訊
parsepilot --help

# 檢視版本
parsepilot -V

# 解析一個 JSON 檔案
parsepilot parse config.json

# 以表格形式輸出 YAML
parsepilot parse data.yaml -f table

# 偵測未知檔案的格式與編碼
parsepilot detect mystery_file

# 列出所有支援的檔案格式
parsepilot list
```

### 一分鐘上手

```bash
# 1️⃣ 解析設定檔
parsepilot parse .env -f table

# 2️⃣ 批次掃描目前目錄
parsepilot batch ./ -r --ext .json .yaml .toml

# 3️⃣ 在日誌中搜尋錯誤
parsepilot search "ERROR" ./logs/ -r

# 4️⃣ 檢視專案檔案統計
parsepilot stats ./src/ -r

# 5️⃣ 開啟 TUI 互動儀表板
parsepilot serve ./config/
```

---

## 📖 詳細使用指南

### `parse` — 解析檔案

解析指定檔案並以結構化格式輸出內容。

```bash
# 基本用法
parsepilot parse <檔案路徑>

# 指定輸出格式
parsepilot parse config.json -f json
parsepilot parse config.json -f yaml
parsepilot parse config.json -f table
parsepilot parse config.json -f tree
parsepilot parse config.json -f text

# 指定編碼（預設自動偵測）
parsepilot parse data_gbk.txt -e gbk

# 強制指定檔案格式類型
parsepilot parse no_extension_file -t json

# 精簡輸出（省略元資料）
parsepilot parse config.json -c

# 停用彩色輸出
parsepilot parse config.json --no-color
```

**可用參數：**

| 參數 | 縮寫 | 說明 | 預設值 |
|:---|:---|:---|:---|
| `--format` | `-f` | 輸出格式：`json` / `yaml` / `table` / `tree` / `text` | `text` |
| `--encoding` | `-e` | 字元編碼 | `auto`（自動偵測） |
| `--type` | `-t` | 強制指定檔案格式類型 | 自動偵測 |
| `--compact` | `-c` | 精簡輸出，省略元資料 | `false` |
| `--no-color` | | 停用彩色輸出 | `false` |

---

### `detect` — 偵測檔案格式與編碼

智慧偵測檔案的格式類型、字元編碼等元資訊。

```bash
# 基本偵測（簡潔輸出）
parsepilot detect config.json
# 輸出範例：json    utf-8    1.2 KB    config.json

# 詳細偵測模式
parsepilot detect unknown_file -v
# 輸出範例：
# File:       unknown_file
# Format:     properties
# Encoding:   gbk
# Size:       4.5 KB
# Extension:  (none)
# Extensions: .properties
# Magic Bytes: 23 50 52 4f 50 ...
# ASCII:      #PRO...
```

**可用參數：**

| 參數 | 縮寫 | 說明 | 預設值 |
|:---|:---|:---|:---|
| `--verbose` | `-v` | 顯示詳細偵測資訊 | `false` |

---

### `batch` — 批次解析

批次解析多個檔案或整個目錄，支援遞迴掃描。

```bash
# 批次解析多個檔案
parsepilot batch config.json data.yaml settings.toml

# 遞迴掃描目錄
parsepilot batch ./config/ -r

# 指定輸出格式
parsepilot batch ./config/ -r -f json

# 限制遞迴深度
parsepilot batch ./ -r -d 3

# 僅處理特定副檔名的檔案
parsepilot batch ./src/ -r --ext .json .yaml .toml

# 排除特定目錄
parsepilot batch ./ -r --exclude node_modules .git __pycache__

# 限制處理檔案數量
parsepilot batch ./ -r --limit 100
```

**可用參數：**

| 參數 | 縮寫 | 說明 | 預設值 |
|:---|:---|:---|:---|
| `--recursive` | `-r` | 遞迴掃描子目錄 | `false` |
| `--depth` | `-d` | 最大遞迴深度 | `10` |
| `--format` | `-f` | 輸出格式：`json` / `yaml` / `table` / `tree` / `text` | `table` |
| `--encoding` | `-e` | 字元編碼 | `auto` |
| `--exclude` | | 排除的目錄名稱 | 無 |
| `--ext` | | 僅處理指定副檔名 | 全部 |
| `--limit` | | 最大處理檔案數 | `1000` |

---

### `stats` — 檔案統計

對檔案或目錄進行統計分析，展示格式分佈、編碼分佈等資訊。

```bash
# 統計單一目錄
parsepilot stats ./src/

# 遞迴統計
parsepilot stats ./project/ -r

# 以表格形式輸出
parsepilot stats ./src/ -r -f table

# 以 JSON 形式輸出（便於程式處理）
parsepilot stats ./src/ -r -f json

# 指定高頻詞數量
parsepilot stats ./README.md --top-words 20
```

**可用參數：**

| 參數 | 縮寫 | 說明 | 預設值 |
|:---|:---|:---|:---|
| `--recursive` | `-r` | 遞迴掃描子目錄 | `false` |
| `--format` | `-f` | 輸出格式：`json` / `yaml` / `table` / `text` | `text` |
| `--top-words` | | 顯示高頻詞數量 | `10` |

**輸出範例：**

```
File Statistics
  Total Files:     156
  Total Size:      2.3 MB
  Total Lines:     18,432
  Processing Time: 0.12s
  Errors:          0

Format Distribution:
         json:   42 ( 26.9%) #############
         yaml:   28 ( 17.9%) #########
          csv:   15 (  9.6%) #####
         toml:   12 (  7.7%) ####
         text:   59 ( 37.8%) ##################
```

---

### `search` — 搜尋與過濾

在檔案中搜尋文字模式，支援正規表示式，匹配結果高亮顯示。

```bash
# 基本文字搜尋
parsepilot search "ERROR" ./logs/

# 遞迴搜尋
parsepilot search "TODO" ./src/ -r

# 使用正規表示式
parsepilot search "error|warning|critical" ./logs/ --regex

# 區分大小寫
parsepilot search "Error" ./logs/ --case-sensitive

# 限定搜尋檔案類型
parsepilot search "import" ./src/ -r --ext .py

# 限制每個檔案的匹配結果數
parsepilot search "config" ./ -r -m 10
```

**可用參數：**

| 參數 | 縮寫 | 說明 | 預設值 |
|:---|:---|:---|:---|
| `--recursive` | `-r` | 遞迴掃描子目錄 | `false` |
| `--regex` | | 使用正規表示式 | `false` |
| `--ignore-case` | `-i` | 忽略大小寫 | `true` |
| `--case-sensitive` | | 區分大小寫 | `false` |
| `--max-results` | `-m` | 每個檔案最大匹配數 | `50` |
| `--ext` | | 僅搜尋指定副檔名 | 全部 |

---

### `serve` — TUI 互動式儀表板

在終端中開啟互動式儀表板，視覺化瀏覽已解析的檔案。

```bash
# 瀏覽指定目錄
parsepilot serve ./config/

# 遞迴瀏覽
parsepilot serve ./project/ -r

# 瀏覽多個路徑
parsepilot serve ./src/ ./config/ ./data/
```

> **提示**：在互動模式下按 `Ctrl+C` 可退出儀表板。非互動終端（如管道輸出）會自動降級為靜態儀表板。

**可用參數：**

| 參數 | 縮寫 | 說明 | 預設值 |
|:---|:---|:---|:---|
| `--recursive` | `-r` | 遞迴掃描子目錄 | `false` |

---

### `list` — 列出支援的格式

檢視 ParsePilot-CLI 支援的所有檔案格式及其對應副檔名。

```bash
# 以表格形式列出
parsepilot list

# 以 JSON 形式列出
parsepilot list -f json

# 以 YAML 形式列出
parsepilot list -f yaml
```

**可用參數：**

| 參數 | 縮寫 | 說明 | 預設值 |
|:---|:---|:---|:---|
| `--format` | `-f` | 輸出格式：`json` / `yaml` / `table` / `text` | `table` |

---

## 💡 設計理念與迭代規劃

### 設計理念

ParsePilot-CLI 的核心設計哲學是 **「簡單即力量」**：

1. **零依賴原則** — 完全依賴 Python 標準庫，避免引入第三方套件帶來的版本衝突與安全風險
2. **約定優於設定** — 自動偵測檔案格式與編碼，大多數情況下無需手動指定參數
3. **漸進式複雜度** — 簡單場景一行指令搞定，複雜場景提供豐富的參數組合
4. **管道友善** — 所有子命令的輸出均可透過管道傳遞給其他工具處理

### 架構概覽

```
parsepilot_cli/
├── cli.py              # CLI 進入點，argparse 指令解析
├── config.py           # 設定管理
├── core/
│   ├── detector.py     # 檔案格式偵測（副檔名 + Magic Bytes）
│   ├── encoder.py      # 字元編碼自動偵測
│   ├── parser.py       # 統一解析引擎 + 註冊器
│   ├── converter.py   # 輸出格式轉換器
│   ├── stats.py        # 統計分析引擎
│   └── parsers/        # 各格式解析器（可插拔註冊）
│       ├── json_parser.py
│       ├── yaml_parser.py
│       ├── toml_parser.py
│       ├── xml_parser.py
│       ├── csv_parser.py
│       ├── ini_parser.py
│       ├── html_parser.py
│       ├── markdown_parser.py
│       ├── text_parser.py
│       ├── log_parser.py
│       ├── env_parser.py
│       ├── kv_parser.py
│       └── properties_parser.py
├── tui/
│   └── dashboard.py    # TUI 互動式儀表板
└── utils/
    ├── colors.py       # 終端彩色輸出
    └── formatting.py   # 格式化工具（表格、樹狀、YAML 等）
```

### 迭代規劃

- [x] **v1.0** — 核心解析引擎，支援 13 種格式解析器
- [x] **v1.0** — 自動編碼偵測（BOM + UTF-8 + CJK 頻率分析）
- [x] **v1.0** — 7 大子命令與 5 種輸出格式
- [x] **v1.0** — TUI 互動式儀表板
- [ ] **v1.1** — 增量解析模式（監聽檔案變更，即時更新）
- [ ] **v1.2** — 外掛系統（支援自訂解析器動態載入）
- [ ] **v1.3** — 輸出至檔案（`-o` 參數支援寫入檔案）
- [ ] **v2.0** — JSON Schema / JSONPath 查詢支援
- [ ] **v2.0** — 檔案差異對比（diff 模式）

---

## 📦 安裝與部署

### 環境需求

- **Python** >= 3.9
- **作業系統**：Linux / macOS / Windows（跨平台）
- **終端**：支援 ANSI 跳脫碼的終端（彩色輸出）

### 安裝方式

```bash
# 方式一：從 PyPI 安裝（推薦）
pip install parsepilot-cli

# 方式二：從原始碼安裝
git clone https://github.com/your-org/parsepilot-cli.git
cd parsepilot-cli
pip install .

# 方式三：開發模式安裝（貢獻程式碼時使用）
git clone https://github.com/your-org/parsepilot-cli.git
cd parsepilot-cli
pip install -e .
```

### 驗證安裝

```bash
parsepilot -V
# 輸出：parsepilot 1.0.0

parsepilot list
# 應顯示所有支援的檔案格式列表
```

---

## 🤝 貢獻指南

我們歡迎並感謝所有形式的貢獻！無論是提交 Bug 回報、改進文件，還是貢獻程式碼。

### 開發流程

```bash
# 1. Fork 並克隆倉庫
git clone https://github.com/your-username/parsepilot-cli.git
cd parsepilot-cli

# 2. 安裝開發模式
pip install -e .

# 3. 執行測試
python -m pytest tests/

# 4. 建立功能分支並開發
git checkout -b feature/my-new-feature

# 5. 提交程式碼
git commit -m "feat: add my new feature"

# 6. 推送並建立 Pull Request
git push origin feature/my-new-feature
```

### 新增解析器

```python
# 在 parsepilot_cli/core/parsers/ 下建立新檔案，例如 myformat_parser.py
from parsepilot_cli.core.parser import BaseParser, register_parser

@register_parser("myformat", [".myf", ".myfmt"])
class MyFormatParser(BaseParser):
    def parse(self, content: str) -> dict:
        # 在此實作解析邏輯
        return {"data": parsed_data}
```

### 程式碼規範

- 遵循 **PEP 8** 編碼規範
- 使用**型別註解**（Type Annotations）
- 撰寫**英文文件字串**（Docstrings）
- **保持零外部依賴**原則

### 提交 Pull Request

1. Fork 本倉庫
2. 建立功能分支（`feature/xxx` 或 `fix/xxx`）
3. 進行修改並撰寫測試
4. 確保所有測試通過
5. 提交 Pull Request

---

## 📄 開源授權

本專案基於 **[MIT License](LICENSE)** 開源。

```
MIT License

Copyright (c) 2024 ParsePilot Team

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software...
```

</details>

---

<a name="en"></a>

<details>
<summary><h2>🇺🇸 English</h2></summary>

## 🎉 Introduction

**ParsePilot-CLI** is a **lightweight terminal file intelligent parsing engine** built for developers. It is built entirely on the **Python standard library** with **zero external dependencies** — just install and go.

Whether you're working with **structured data** like JSON, YAML, and TOML, **config and text files** like CSV, logs, and .env, or **source code in 30+ programming languages**, ParsePilot-CLI automatically detects file formats and encodings, presenting parsed results in a structured and readable way.

```
┌─────────────────────────────────────────────────────────┐
│                    ParsePilot-CLI                        │
│                                                         │
│   📄 Input File  ──▶  🔍 Smart Detection  ──▶  📊 Structured Output │
│                  · Format ID        · JSON               │
│                  · Encoding Detect  · YAML               │
│                  · Magic Bytes     · Table / Tree        │
│                                   · Text                │
└─────────────────────────────────────────────────────────┘
```

### Use Cases

- 🔧 **Daily Development** — Quickly inspect config files (JSON / YAML / TOML / INI / .env)
- 📊 **Data Analysis** — Batch parse CSV / TSV / JSONL data files
- 🔎 **Log Investigation** — Search for keywords in log files with highlighted matches
- 🏗️ **Project Auditing** — Analyze file format distribution and encoding across a project
- 📂 **File Migration** — Detect format and encoding info for all files in a directory

---

## ✨ Key Features

| Feature | Description |
|:---|:---|
| 🚫 **Zero Dependencies** | Built entirely on the Python standard library — works out of the box |
| 📂 **30+ File Formats** | JSON, JSONL, YAML, TOML, XML, CSV, TSV, PSV, INI, HTML, Markdown, plain text, logs, .env, key-value pairs, Java Properties, and 30+ programming language source files |
| 🔍 **Auto Encoding Detection** | Supports UTF-8, GBK, GB2312, GB18030, Big5, Shift-JIS, EUC-JP, ISO-8859-1, Windows-1252, and more |
| 🧬 **Dual Format Detection** | Extension mapping + Magic Bytes (file signature) dual detection mechanism |
| 🎛️ **7 Subcommands** | `parse` · `detect` · `batch` · `stats` · `search` · `serve` · `list` |
| 📋 **5 Output Formats** | JSON, YAML, Table, Tree, Text |
| 🖥️ **TUI Interactive Dashboard** | Browse parsed files interactively within your terminal |
| 📦 **Batch Processing** | Recursive directory scanning, file filtering, and batch parsing |
| 🎨 **Colored Terminal Output** | Auto-detects terminal capabilities for color highlighting and formatting |
| ⚡ **High Performance** | Pure Python implementation — fast startup, low memory footprint |

---

## 🚀 Quick Start

### Installation

```bash
# Install from PyPI (recommended)
pip install parsepilot-cli

# Install from source
git clone https://github.com/your-org/parsepilot-cli.git
cd parsepilot-cli
pip install .
```

> **Requirements**: Python 3.9 or later. No third-party dependencies needed.

### Basic Usage

```bash
# Show help
parsepilot --help

# Show version
parsepilot -V

# Parse a JSON file
parsepilot parse config.json

# Output YAML as a table
parsepilot parse data.yaml -f table

# Detect format and encoding of an unknown file
parsepilot detect mystery_file

# List all supported file formats
parsepilot list
```

### One-Minute Tour

```bash
# 1️⃣ Parse a config file
parsepilot parse .env -f table

# 2️⃣ Batch scan the current directory
parsepilot batch ./ -r --ext .json .yaml .toml

# 3️⃣ Search for errors in logs
parsepilot search "ERROR" ./logs/ -r

# 4️⃣ View project file statistics
parsepilot stats ./src/ -r

# 5️⃣ Open the TUI interactive dashboard
parsepilot serve ./config/
```

---

## 📖 Detailed Usage Guide

### `parse` — Parse Files

Parse a specified file and output its content in a structured format.

```bash
# Basic usage
parsepilot parse <file-path>

# Specify output format
parsepilot parse config.json -f json
parsepilot parse config.json -f yaml
parsepilot parse config.json -f table
parsepilot parse config.json -f tree
parsepilot parse config.json -f text

# Specify encoding (auto-detected by default)
parsepilot parse data_gbk.txt -e gbk

# Force a specific file format type
parsepilot parse no_extension_file -t json

# Compact output (omit metadata)
parsepilot parse config.json -c

# Disable colored output
parsepilot parse config.json --no-color
```

**Available Options:**

| Option | Short | Description | Default |
|:---|:---|:---|:---|
| `--format` | `-f` | Output format: `json` / `yaml` / `table` / `tree` / `text` | `text` |
| `--encoding` | `-e` | Character encoding | `auto` (auto-detect) |
| `--type` | `-t` | Force file format type | Auto-detect |
| `--compact` | `-c` | Compact output, omit metadata | `false` |
| `--no-color` | | Disable colored output | `false` |

---

### `detect` — Detect File Format & Encoding

Intelligently detect a file's format type, character encoding, and other metadata.

```bash
# Basic detection (concise output)
parsepilot detect config.json
# Example output: json    utf-8    1.2 KB    config.json

# Verbose detection mode
parsepilot detect unknown_file -v
# Example output:
# File:       unknown_file
# Format:     properties
# Encoding:   gbk
# Size:       4.5 KB
# Extension:  (none)
# Extensions: .properties
# Magic Bytes: 23 50 52 4f 50 ...
# ASCII:      #PRO...
```

**Available Options:**

| Option | Short | Description | Default |
|:---|:---|:---|:---|
| `--verbose` | `-v` | Show detailed detection info | `false` |

---

### `batch` — Batch Parse

Batch parse multiple files or entire directories with recursive scanning support.

```bash
# Batch parse multiple files
parsepilot batch config.json data.yaml settings.toml

# Recursively scan a directory
parsepilot batch ./config/ -r

# Specify output format
parsepilot batch ./config/ -r -f json

# Limit recursion depth
parsepilot batch ./ -r -d 3

# Only process specific file extensions
parsepilot batch ./src/ -r --ext .json .yaml .toml

# Exclude specific directories
parsepilot batch ./ -r --exclude node_modules .git __pycache__

# Limit the number of files to process
parsepilot batch ./ -r --limit 100
```

**Available Options:**

| Option | Short | Description | Default |
|:---|:---|:---|:---|
| `--recursive` | `-r` | Recursively scan subdirectories | `false` |
| `--depth` | `-d` | Maximum recursion depth | `10` |
| `--format` | `-f` | Output format: `json` / `yaml` / `table` / `tree` / `text` | `table` |
| `--encoding` | `-e` | Character encoding | `auto` |
| `--exclude` | | Directory names to exclude | None |
| `--ext` | | Only process specified extensions | All |
| `--limit` | | Maximum number of files to process | `1000` |

---

### `stats` — File Statistics

Analyze files and directories with detailed statistics including format distribution and encoding breakdown.

```bash
# Stats for a single directory
parsepilot stats ./src/

# Recursive stats
parsepilot stats ./project/ -r

# Output as a table
parsepilot stats ./src/ -r -f table

# Output as JSON (for programmatic use)
parsepilot stats ./src/ -r -f json

# Specify number of top words
parsepilot stats ./README.md --top-words 20
```

**Available Options:**

| Option | Short | Description | Default |
|:---|:---|:---|:---|
| `--recursive` | `-r` | Recursively scan subdirectories | `false` |
| `--format` | `-f` | Output format: `json` / `yaml` / `table` / `text` | `text` |
| `--top-words` | | Number of top words to display | `10` |

**Example Output:**

```
File Statistics
  Total Files:     156
  Total Size:      2.3 MB
  Total Lines:     18,432
  Processing Time: 0.12s
  Errors:          0

Format Distribution:
         json:   42 ( 26.9%) #############
         yaml:   28 ( 17.9%) #########
          csv:   15 (  9.6%) #####
         toml:   12 (  7.7%) ####
         text:   59 ( 37.8%) ##################
```

---

### `search` — Search & Filter

Search for text patterns in files with regex support and highlighted match results.

```bash
# Basic text search
parsepilot search "ERROR" ./logs/

# Recursive search
parsepilot search "TODO" ./src/ -r

# Use regular expressions
parsepilot search "error|warning|critical" ./logs/ --regex

# Case-sensitive search
parsepilot search "Error" ./logs/ --case-sensitive

# Limit search to specific file types
parsepilot search "import" ./src/ -r --ext .py

# Limit matches per file
parsepilot search "config" ./ -r -m 10
```

**Available Options:**

| Option | Short | Description | Default |
|:---|:---|:---|:---|
| `--recursive` | `-r` | Recursively scan subdirectories | `false` |
| `--regex` | | Treat pattern as a regular expression | `false` |
| `--ignore-case` | `-i` | Case-insensitive search | `true` |
| `--case-sensitive` | | Case-sensitive search | `false` |
| `--max-results` | `-m` | Maximum matches per file | `50` |
| `--ext` | | Only search specified extensions | All |

---

### `serve` — TUI Interactive Dashboard

Launch an interactive terminal dashboard to visually browse parsed files.

```bash
# Browse a specific directory
parsepilot serve ./config/

# Recursive browsing
parsepilot serve ./project/ -r

# Browse multiple paths
parsepilot serve ./src/ ./config/ ./data/
```

> **Tip**: Press `Ctrl+C` to exit the dashboard in interactive mode. Non-interactive terminals (e.g., piped output) automatically fall back to a static dashboard view.

**Available Options:**

| Option | Short | Description | Default |
|:---|:---|:---|:---|
| `--recursive` | `-r` | Recursively scan subdirectories | `false` |

---

### `list` — List Supported Formats

View all file formats supported by ParsePilot-CLI and their associated extensions.

```bash
# List as a table
parsepilot list

# List as JSON
parsepilot list -f json

# List as YAML
parsepilot list -f yaml
```

**Available Options:**

| Option | Short | Description | Default |
|:---|:---|:---|:---|
| `--format` | `-f` | Output format: `json` / `yaml` / `table` / `text` | `table` |

---

## 💡 Design Philosophy & Roadmap

### Design Philosophy

ParsePilot-CLI is guided by the principle of **"Simplicity is Power"**:

1. **Zero Dependency Principle** — Rely solely on the Python standard library to avoid version conflicts and security risks from third-party packages
2. **Convention over Configuration** — Auto-detect file formats and encodings so most use cases require no manual parameters
3. **Progressive Complexity** — One-liner commands for simple tasks; rich parameter combinations for advanced scenarios
4. **Pipeline Friendly** — All subcommand outputs can be piped to other tools for further processing

### Architecture Overview

```
parsepilot_cli/
├── cli.py              # CLI entry point, argparse command parsing
├── config.py           # Configuration management
├── core/
│   ├── detector.py     # File format detection (extension + Magic Bytes)
│   ├── encoder.py      # Character encoding auto-detection
│   ├── parser.py       # Unified parsing engine + registry
│   ├── converter.py     # Output format converter
│   ├── stats.py        # Statistics analysis engine
│   └── parsers/        # Per-format parsers (plug-in registration)
│       ├── json_parser.py
│       ├── yaml_parser.py
│       ├── toml_parser.py
│       ├── xml_parser.py
│       ├── csv_parser.py
│       ├── ini_parser.py
│       ├── html_parser.py
│       ├── markdown_parser.py
│       ├── text_parser.py
│       ├── log_parser.py
│       ├── env_parser.py
│       ├── kv_parser.py
│       └── properties_parser.py
├── tui/
│   └── dashboard.py     # TUI interactive dashboard
└── utils/
    ├── colors.py        # Terminal colored output
    └── formatting.py    # Formatting utilities (table, tree, YAML, etc.)
```

### Roadmap

- [x] **v1.0** — Core parsing engine with 13 format parsers
- [x] **v1.0** — Auto encoding detection (BOM + UTF-8 + CJK frequency analysis)
- [x] **v1.0** — 7 subcommands with 5 output formats
- [x] **v1.0** — TUI interactive dashboard
- [ ] **v1.1** — Incremental parsing mode (watch file changes, real-time updates)
- [ ] **v1.2** — Plugin system (dynamic loading of custom parsers)
- [ ] **v1.3** — Output to file (`-o` option for writing results to files)
- [ ] **v2.0** — JSON Schema / JSONPath query support
- [ ] **v2.0** — File diff comparison mode

---

## 📦 Installation & Deployment

### Requirements

- **Python** >= 3.9
- **OS**: Linux / macOS / Windows (cross-platform)
- **Terminal**: ANSI escape code support recommended (for colored output)

### Installation Methods

```bash
# Method 1: Install from PyPI (recommended)
pip install parsepilot-cli

# Method 2: Install from source
git clone https://github.com/your-org/parsepilot-cli.git
cd parsepilot-cli
pip install .

# Method 3: Development mode (for contributors)
git clone https://github.com/your-org/parsepilot-cli.git
cd parsepilot-cli
pip install -e .
```

### Verify Installation

```bash
parsepilot -V
# Output: parsepilot 1.0.0

parsepilot list
# Should display the full list of supported file formats
```

---

## 🤝 Contributing

We welcome and appreciate contributions of all kinds — bug reports, documentation improvements, or code changes.

### Development Workflow

```bash
# 1. Fork and clone the repository
git clone https://github.com/your-username/parsepilot-cli.git
cd parsepilot-cli

# 2. Install in development mode
pip install -e .

# 3. Run tests
python -m pytest tests/

# 4. Create a feature branch
git checkout -b feature/my-new-feature

# 5. Commit your changes
git commit -m "feat: add my new feature"

# 6. Push and open a Pull Request
git push origin feature/my-new-feature
```

### Adding a New Parser

```python
# Create a new file under parsepilot_cli/core/parsers/, e.g., myformat_parser.py
from parsepilot_cli.core.parser import BaseParser, register_parser

@register_parser("myformat", [".myf", ".myfmt"])
class MyFormatParser(BaseParser):
    def parse(self, content: str) -> dict:
        # Implement your parsing logic here
        return {"data": parsed_data}
```

### Code Style

- Follow **PEP 8** conventions
- Use **type annotations**
- Write **English docstrings**
- Maintain the **zero external dependencies** principle

### Pull Request Process

1. Fork this repository
2. Create a feature branch (`feature/xxx` or `fix/xxx`)
3. Make your changes and add tests
4. Ensure all tests pass
5. Submit a Pull Request

---

## 📄 License

This project is released under the **[MIT License](LICENSE)**.

```
MIT License

Copyright (c) 2024 ParsePilot Team

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software...
```

</details>
