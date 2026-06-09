# Bookmark Rename — 智能书签整理工具

> 一键把任意数量、任意来源、任意杂乱状态的书签 HTML 整理为符合 SOP V1.0 标准的 Chrome 可导入 HTML。
> 集成 GitHub Stars 自动拉取 + LLM 中文描述生成 + 类型过滤 + 守护监听 4 大能力。

[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://python.org)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![SOP](https://img.shields.io/badge/SOP-V1.0-orange)](docs/SOP.md)

---

## 📑 目录

- [快速开始](#-快速开始)
- [核心能力](#-核心能力)
- [4 大扩展](#-4-大扩展)
- [典型用法](#-典型用法)
- [项目结构](#-项目结构)
- [测试](#-测试)
- [详细文档](#-详细文档)
- [依赖与限制](#-依赖与限制)

---

## 🚀 快速开始

### 1. 安装依赖

```bash
# Python 3.10+ （必需）
python3 --version

# gh CLI （必需 - Stars 拉取强约束走 gh，不直 curl GitHub API）
# Linux/WSL
sudo apt install gh
# macOS
brew install gh
# Windows
winget install GitHub.CLI

# gh 认证（必需）
gh auth login
```

### 2. 克隆 / 下载本项目

```bash
# 方式 A：克隆
git clone <repo-url> bookmark_rename
cd bookmark_rename

# 方式 B：直接下载 ZIP 解压
```

### 3. 跑第一个例子

```bash
# 单行命令：合并 2 个源 HTML + 拉 Stars + LLM 中文 + 自动打开 Typora
python3 src/bookmark_sop.py \
  examples/input/sample1_github.html \
  examples/input/sample2_default.html \
  -o examples/output/first_run.html \
  --root "💰 我的书签" \
  --llm --open
```

**输出**：
- `examples/output/first_run.html` — 可直接导入 Chrome 的 HTML
- Typora 窗口自动弹出审阅

### 4. 验证

```bash
# 跑测试
python3 tests/test_pipeline.py

# 跑示例（4 大扩展全开）
bash examples/run_full_demo.sh
```

---

## 💪 核心能力

工具实现 SOP V1.0 全流程，10 大核心能力：

| 能力 | 实现 | 规范对应 |
|---|---|---|
| **HTML 解析** | 正则抓 `<A HREF>` 节点 | SOP §10 Phase 1 |
| **类型识别** | 区分 github / web / video | 扩展 3 |
| **去重** | GitHub: `owner/repo` 键；非 GitHub: 完整 URL | SOP §7 |
| **拉 Stars** | **`gh repo view --json stargazerCount`** 强约束 | SOP §8 |
| **拉英文描述** | 同 gh 命令顺带取 `description` | SOP §8.2 |
| **LLM 中文生成** | DeepSeek Anthropic 协议，≤20 字动宾结构 | SOP §9 + 扩展 1 |
| **Stars 格式化** | `1234 → 1.2k`，`12345 → 12.3k` | SOP §8.4 |
| **排序** | 组内按 Stars 降序 | SOP §6.1 |
| **分类** | ① 读 group_config.json ② 兜底 "📦 未分类" | SOP §5 |
| **HTML 渲染** | 标准 Netscape Bookmark File Format | SOP §11 |

### 健壮性（6 类 fallback）

- ✅ gh CLI 未装 → 友好提示 + 走 `--skip-gh` 路径
- ✅ gh 仓库 404 → 跳过该条目
- ✅ gh 超时（默认 15s）→ 跳过
- ✅ gh JSON 损坏 → 跳过
- ✅ LLM API 失败 → 降级启发式截英文前 20 字
- ✅ LLM 描述含标点/前缀 → 自动清理 + 截断到 20 字

---

## 🔌 4 大扩展

### 扩展 1：LLM 中文描述

```bash
python3 src/bookmark_sop.py in.html -o out.html --llm
```

**行为**：调 DeepSeek (Anthropic 协议) 把 `description` 字段从英文翻成 ≤20 字中文动宾结构。

**示例**：
| 英文原描述 | LLM 翻译 |
|---|---|
| `TradingAgents: Multi-Agents LLM Financial Trading Framework` | 构建多代理金融交易框架 |
| `An AI Hedge Fund Team` | 组建人工智能对冲基金团队 |
| `Financial data platform for analysts, quants and AI agents` | 提供金融数据给分析师和智能体 |

**API Key 4 级 fallback**：
1. `DEEPSEEK_API_KEY` 环境变量
2. `HERMES_LLM_KEY` 环境变量
3. `~/.hermes/.env` 文件
4. 工具内置默认 key（可改源码替换）

### 扩展 2：自动 Typora 打开

```bash
python3 src/bookmark_sop.py in.html -o out.html --open
```

**行为**：写完输出 HTML 后调 `~/.hermes/scripts/open_typora.sh` 用 Typora 打开。

**前置条件**：
- Typora 已装在 `<TYpora 安装路径>\Typora.exe`（如 Windows `D:\Software\Typora.exe`，macOS `/Applications/Typora.app`）
- 已创建 `~/.hermes/scripts/open_typora.sh`（见 [docs/TYpora_SETUP.md](docs/TYpora_SETUP.md)）

**降级**：脚本不存在 → 仅打印提示，不报错。

### 扩展 3：URL 类型过滤 + 自动分组

```bash
# 只处理 GitHub
python3 src/bookmark_sop.py in.html -o out.html --type github

# 自动 3 分组（github/web/video）
python3 src/bookmark_sop.py in.html -o out.html --type all
```

**自动分组规则**（当 `--type all` 且未传 `group_config`）：
- `⭐ GitHub 仓库` — github.com 链接
- `🌐 网页工具` — 非 GitHub/非视频
- `🎬 视频` — youtube.com / bilibili.com / vimeo.com / youtu.be

### 扩展 4：Watch 守护监听

```bash
# 前台监听（手动 Ctrl+C 停）
python3 src/bookmark_sop.py \
  --watch /path/to/inbox/ \
  -o /path/to/live.html \
  --root "💰 Live" \
  --llm --open \
  --watch-interval 10

# 后台长跑（nohup）
nohup python3 src/bookmark_sop.py \
  --watch /path/to/inbox/ \
  -o /path/to/live.html \
  --llm \
  --watch-interval 10 \
  > ~/.hermes/logs/bookmark_watch.log 2>&1 &

# 接 cron（每 5 分钟扫一次，5 分钟延迟可接受时用这个）
# crontab -e，加：
*/5 * * * * /usr/bin/python3 /path/to/bookmark_rename/src/bookmark_sop.py \
  /path/to/inbox/*.html \
  -o /path/to/bookmarks_live.html \
  --root "💰 My Bookmarks" --llm \
  >> ~/.hermes/logs/bookmark_cron.log 2>&1
```

**行为**：长跑进程每 N 秒扫 inbox 目录，HTML 落入自动合并到 output（含已存在 output 的增量合并）。

---

## 📖 典型用法

### 用法 1：合并 2 个 GitHub 源

```bash
python3 src/bookmark_sop.py \
  examples/input/sample1_github.html \
  examples/input/sample2_default.html \
  -o examples/output/out_lgq.html \
  --root "💰 My Bookmarks" \
  --group-config examples/input/groups.json \
  --llm --open
```

**结果**：
- 10 条原始 → 8 条去重
- 3 分组：🤖 炒股 AI Agent (3) / 💰 金融数据接口 (4) / 📦 未分类 (1)
- 每个仓库含真实 Stars + LLM 中文描述
- Typora 自动打开

### 用法 2：混合源自动分类

```bash
python3 src/bookmark_sop.py \
  examples/input/mixed.html \
  -o examples/output/out_mixed.html \
  --root "💰 学术资源" \
  --type all
```

**结果**：
- 自动 3 分组：⭐ GitHub 仓库 / 🌐 网页工具 / 🎬 视频

### 用法 3：纯离线（无 gh / 无 LLM）

```bash
python3 src/bookmark_sop.py \
  in.html -o out.html \
  --skip-gh
```

**结果**：
- Stars = `0`
- 描述 = 英文前 20 字（启发式截断）

### 用法 4：监听 inbox 自动整理

```bash
mkdir -p /tmp/inbox
python3 src/bookmark_sop.py \
  --watch /tmp/inbox/ \
  -o /tmp/live.html \
  --root "💰 Live" \
  --llm --open \
  --watch-interval 5

# 然后任何 HTML 丢进 /tmp/inbox/ → 5 秒内自动整理
cp anywhere.html /tmp/inbox/test.html
```

---

## 📂 项目结构

```
bookmark_rename/
├── README.md                  # 本文件（快速开始 + 能力总览）
├── docs/
│   ├── SOP.md                 # SOP V1.0 完整规范（19 节）
│   ├── ARCHITECTURE.md        # 架构设计（Pipeline + 8 Phase）
│   ├── CLI_REFERENCE.md       # CLI 完整参数参考
│   ├── EXAMPLES.md            # 10 个完整使用案例
│   └── TYpora_SETUP.md        # Typora 集成前置条件
├── src/
│   └── bookmark_sop.py        # 核心工具（300 行）
├── tests/
│   ├── test_pipeline.py       # 端到端 pipeline 测试
│   ├── test_render.py         # HTML 渲染器测试
│   ├── test_gh_view.py        # gh CLI 集成测试
│   ├── test_llm.py            # LLM 中文生成测试
│   └── test_watch.py          # Watch 模式测试
├── examples/
│   ├── input/                 # 示例输入 HTML
│   │   ├── sample1_github.html
│   │   ├── sample2_default.html
│   │   ├── mixed.html
│   │   └── groups.json
│   ├── output/                # 示例输出 HTML
│   │   ├── out_lgq.html
│   │   ├── out_mixed.html
│   │   └── out_first_run.html
│   └── run_full_demo.sh       # 4 大扩展全开演示脚本
├── requirements.txt           # 依赖列表
├── LICENSE                    # MIT
└── CHANGELOG.md               # 版本历史
```

---

## 🧪 测试

```bash
# 跑全部测试
python3 tests/test_pipeline.py
python3 tests/test_render.py
python3 tests/test_gh_view.py
python3 tests/test_llm.py
python3 tests/test_watch.py

# 跑全部 + 详细
for t in tests/test_*.py; do echo "=== $t ==="; python3 $t; done
```

**测试覆盖**：
- `test_pipeline.py` — 端到端：解析 → 去重 → 拉 Stars → 排序 → 渲染
- `test_render.py` — HTML 渲染器：DL 平衡 / 转义 / 嵌套
- `test_gh_view.py` — gh CLI 集成（mock + 真实）
- `test_llm.py` — LLM 中文生成 + 4 类 fallback
- `test_watch.py` — Watch 模式增量合并

---

## 📚 详细文档

| 文档 | 内容 |
|---|---|
| [docs/SOP.md](docs/SOP.md) | SOP V1.0 完整规范（19 节，铁律来源）|
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | 8 Phase 架构 + 数据流 + 决策图 |
| [docs/CLI_REFERENCE.md](docs/CLI_REFERENCE.md) | 11 个参数完整参考 + 7 个示例 |
| [docs/EXAMPLES.md](docs/EXAMPLES.md) | 10 个真实场景使用案例 |
| [docs/TYpora_SETUP.md](docs/TYpora_SETUP.md) | Typora 启动脚本（WSL 专用）|

---

## ⚙️ 依赖与限制

### 必需依赖

| 依赖 | 用途 | 必需性 |
|---|---|---|
| Python 3.10+ | 工具本体 | ✅ 必需 |
| `gh` CLI (GitHub CLI) | 拉 Stars + description | ✅ 必需（除非 `--skip-gh`）|
| `gh auth login` | GitHub 认证 | ✅ 必需（同上）|
| Typora | `--open` 扩展 | ❌ 可选 |

### 可选依赖

| 依赖 | 用途 | 配置位置 |
|---|---|---|
| DeepSeek API key | `--llm` 扩展 | env / `~/.hermes/.env` / 源码 |
| `open_typora.sh` | `--open` 扩展 | `~/.hermes/scripts/` |
| systemd / cron | Watch 模式长跑 | 系统级 |

### 限制

| 局限 | 影响 | 缓解 |
|---|---|---|
| LLM 描述不接 Hermes 主模型 | 中文质量靠 DeepSeek | 改 `gen_cn_desc_with_llm` 的 `base_url` |
| Watch 模式靠 WSL session 保活 | 关机/重启 WSL 后进程没了 | 接 systemd/cron 守护 |
| 没有"重复检测 Stars 变化" | 同仓库 7 天前后两次跑出 Stars 不一样 | 加 `--cache` 持久化 |
| 1 万条以上慢 | 8 仓库 14s，100 仓库 ~3 分钟 | 加并发 |
| 不支持图标 / favicon | Chrome 导入只显示文字 | 不在 SOP 范围内 |

---

## 📝 版本

- **v2.0** (2026-06-09) — 4 大扩展 + gh CLI 强约束 + LLM 中文
- **v1.0** (2026-05-16) — 旧版（`bookmark_rename/test_format.py`，仅 HTML 渲染）

## 📄 License

MIT
