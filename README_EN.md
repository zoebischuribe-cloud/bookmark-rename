# Bookmark Rename — Intelligent Bookmark Organizer

> One-line command: turn any number of chaotic bookmark HTML files from any source into a Chrome-importable HTML that complies with the SOP V1.0 standard.
> Integrates GitHub Stars fetching, LLM-generated Chinese descriptions, URL type filtering, and watch-mode daemon — 4 powerful capabilities in one tool.

[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://python.org)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![SOP](https://img.shields.io/badge/SOP-V1.0-orange)](docs/SOP.md)
[![CI](https://img.shields.io/badge/CI-passing-brightgreen)](.github/workflows/test.yml)

[中文文档](README.md) | English

---

## 📑 Table of Contents

- [Quick Start](#-quick-start)
- [Core Capabilities](#-core-capabilities)
- [4 Extensions](#-4-extensions)
- [Typical Usage](#-typical-usage)
- [Project Structure](#-project-structure)
- [Testing](#-testing)
- [Documentation](#-documentation)
- [Dependencies & Limitations](#-dependencies--limitations)
- [Why Bookmark Rename?](#-why-bookmark-rename)

---

## 🚀 Quick Start

### 1. Install Dependencies

```bash
# Python 3.10+ (required)
python3 --version

# gh CLI (required - Stars fetching goes through gh, not raw curl)
# Linux/WSL
sudo apt install gh
# macOS
brew install gh
# Windows
winget install GitHub.CLI

# Authenticate gh (required)
gh auth login
```

### 2. Clone / Download

```bash
# Option A: Clone
git clone <repo-url> bookmark_rename
cd bookmark_rename

# Option B: Download ZIP and extract
```

### 3. Run Your First Example

```bash
# One-line command: merge 2 source HTMLs + fetch Stars + LLM Chinese + auto-open Typora
python3 src/bookmark_sop.py \
  examples/input/sample1_github.html \
  examples/input/sample2_default.html \
  -o examples/output/first_run.html \
  --root "💰 My Bookmarks" \
  --llm --open
```

**Output**:
- `examples/output/first_run.html` — Chrome-importable HTML
- Typora window auto-pops up for review

### 4. Verify

```bash
# Run tests
python3 tests/test_pipeline.py

# Run full demo
bash examples/run_full_demo.sh
```

---

## 💪 Core Capabilities

The tool implements the full SOP V1.0 pipeline with 10 core capabilities:

| Capability | Implementation | SOP Reference |
|---|---|---|
| **HTML Parsing** | Regex to extract `<A HREF>` nodes | §10 Phase 1 |
| **Type Detection** | Distinguish github / web / video | Extension 3 |
| **Deduplication** | GitHub: `owner/repo` key; non-GitHub: full URL | §7 |
| **Stars Fetching** | **`gh repo view --json stargazerCount`** (hard constraint) | §8 |
| **English Description** | Same gh command, fetch `description` field | §8.2 |
| **LLM Chinese Generation** | DeepSeek Anthropic protocol, ≤20 chars, verb-object structure | §9 + Ext 1 |
| **Stars Formatting** | `1234 → 1.2k`, `12345 → 12.3k` | §8.4 |
| **Sorting** | Within-group, descending by Stars | §6.1 |
| **Grouping** | ① Read group_config.json ② Fallback "📦 Uncategorized" | §5 |
| **HTML Rendering** | Standard Netscape Bookmark File Format | §11 |

### Robustness (6 Fallbacks)

- ✅ gh CLI not installed → friendly prompt + use `--skip-gh`
- ✅ Repo 404 → skip entry
- ✅ gh timeout (default 15s) → skip
- ✅ gh JSON corrupted → skip
- ✅ LLM API failure → fallback to heuristic (truncate English to 20 chars)
- ✅ LLM description has punctuation/prefix → auto-cleanup + truncate to 20 chars

---

## 🔌 4 Extensions

### Extension 1: LLM Chinese Description

```bash
python3 src/bookmark_sop.py in.html -o out.html --llm
```

**Behavior**: Calls DeepSeek (Anthropic protocol) to translate `description` field from English to ≤20-char Chinese, verb-object structure.

**Examples**:
| English Original | LLM Translation |
|---|---|
| `TradingAgents: Multi-Agents LLM Financial Trading Framework` | 构建多代理金融交易框架 |
| `An AI Hedge Fund Team` | 组建人工智能对冲基金团队 |
| `Financial data platform for analysts, quants and AI agents` | 提供金融数据给分析师和智能体 |

**API Key 4-tier Fallback**:
1. `DEEPSEEK_API_KEY` environment variable
2. `HERMES_LLM_KEY` environment variable
3. `~/.hermes/.env` file
4. Built-in default key in source (replaceable)

### Extension 2: Auto-open Typora

```bash
python3 src/bookmark_sop.py in.html -o out.html --open
```

**Behavior**: After writing the output HTML, invokes `~/.hermes/scripts/open_typora.sh` to open with Typora.

**Prerequisites**:
- Typora installed at `<Typora install path>/Typora.exe` (e.g. macOS: `/Applications/Typora.app`)
- `~/.hermes/scripts/open_typora.sh` exists (see [docs/TYpora_SETUP.md](docs/TYpora_SETUP.md))

**Graceful degradation**: Script missing → print notice, don't fail.

### Extension 3: URL Type Filter + Auto-Grouping

```bash
# Only process GitHub
python3 src/bookmark_sop.py in.html -o out.html --type github

# Auto 3-group (github/web/video)
python3 src/bookmark_sop.py in.html -o out.html --type all
```

**Auto-grouping rules** (when `--type all` and no `group_config`):
- `⭐ GitHub Repos` — github.com links
- `🌐 Web Tools` — non-GitHub, non-video
- `🎬 Videos` — youtube.com / bilibili.com / vimeo.com / youtu.be

### Extension 4: Watch Daemon

```bash
# Foreground (Ctrl+C to stop)
python3 src/bookmark_sop.py \
  --watch /path/to/inbox/ \
  -o /path/to/live.html \
  --root "💰 Live" \
  --llm --open \
  --watch-interval 10

# Background (nohup)
nohup python3 src/bookmark_sop.py \
  --watch /path/to/inbox/ \
  -o /path/to/live.html \
  --llm \
  --watch-interval 10 \
  > ~/.hermes/logs/bookmark_watch.log 2>&1 &

# Cron (every 5 min, OK for non-real-time)
# crontab -e, add:
*/5 * * * * /usr/bin/python3 /path/to/bookmark_rename/src/bookmark_sop.py \
  /path/to/inbox/*.html \
  -o /path/to/live.html \
  --root "💰 My Bookmarks" --llm \
  >> ~/.hermes/logs/bookmark_cron.log 2>&1
```

**Behavior**: Long-running process that scans inbox every N seconds, auto-merges new HTML into output (including incremental merge of existing output).

---

## 📖 Typical Usage

### Use Case 1: Merge 2 GitHub Sources

```bash
python3 src/bookmark_sop.py \
  examples/input/sample1_github.html \
  examples/input/sample2_default.html \
  -o examples/output/out_lgq.html \
  --root "💰 My Bookmarks" \
  --group-config examples/input/groups.json \
  --llm --open
```

**Result**:
- 10 raw → 8 unique
- 3 groups: 🤖 炒股 AI Agent (3) / 💰 金融数据接口 (4) / 📦 未分类 (1)
- Each entry with real Stars + LLM Chinese description
- Typora auto-opens

### Use Case 2: Mixed Source Auto-Classification

```bash
python3 src/bookmark_sop.py \
  examples/input/mixed.html \
  -o examples/output/out_mixed.html \
  --root "💰 Academic Resources" \
  --type all
```

**Result**: Auto 3-group: ⭐ GitHub Repos / 🌐 Web Tools / 🎬 Videos

### Use Case 3: Pure Offline (no gh / no LLM)

```bash
python3 src/bookmark_sop.py \
  in.html -o out.html \
  --skip-gh
```

**Result**:
- Stars = `0`
- Description = first 20 chars of English (heuristic)

### Use Case 4: Watch Inbox Auto-Organize

```bash
mkdir -p /tmp/inbox
python3 src/bookmark_sop.py \
  --watch /tmp/inbox/ \
  -o /tmp/live.html \
  --root "💰 Live" \
  --llm --open \
  --watch-interval 5

# Then drop any HTML into /tmp/inbox/ → auto-organized within 5s
cp anywhere.html /tmp/inbox/test.html
```

---

## 📂 Project Structure

```
bookmark_rename/
├── README.md                  # This file (quick start + overview)
├── README_EN.md               # English version
├── docs/
│   ├── SOP.md                 # SOP V1.0 complete spec (15 sections)
│   ├── ARCHITECTURE.md        # 8-Phase pipeline + data flow
│   ├── CLI_REFERENCE.md       # Full CLI parameter reference
│   ├── EXAMPLES.md            # 10 complete use cases
│   └── TYpora_SETUP.md        # Typora integration prerequisites
├── src/
│   └── bookmark_sop.py        # Core tool (300 lines)
├── tests/
│   ├── test_pipeline.py       # End-to-end pipeline tests
│   ├── test_render.py         # HTML renderer tests
│   ├── test_gh_view.py        # gh CLI integration tests
│   ├── test_llm.py            # LLM Chinese generation tests
│   └── test_watch.py          # Watch mode tests
├── examples/
│   ├── input/                 # Sample input HTMLs
│   │   ├── sample1_github.html
│   │   ├── sample2_default.html
│   │   ├── mixed.html
│   │   └── groups.json
│   ├── output/                # Sample output HTMLs (generated)
│   │   ├── demo1_basic.html
│   │   ├── demo2_llm.html
│   │   ├── demo3_typed.html
│   │   └── demo4_full.html
│   └── run_full_demo.sh       # 4-extension full demo script
├── .github/
│   └── workflows/
│       └── test.yml           # GitHub Actions CI
├── requirements.txt           # Dependency list (0 third-party)
├── setup.py                   # pip package config
├── pyproject.toml             # Modern Python packaging
├── LICENSE                    # MIT
└── CHANGELOG.md               # Version history
```

---

## 🧪 Testing

```bash
# Run all tests
python3 tests/test_pipeline.py
python3 tests/test_render.py
python3 tests/test_gh_view.py
python3 tests/test_llm.py
python3 tests/test_watch.py

# Run all with summary
for t in tests/test_*.py; do echo "=== $t ==="; python3 $t; done
```

**Test Coverage**:
- `test_pipeline.py` — End-to-end: parse → dedup → fetch Stars → sort → render
- `test_render.py` — HTML renderer: DL balance / escaping / nesting
- `test_gh_view.py` — gh CLI integration (mock + real)
- `test_llm.py` — LLM Chinese generation + 4 fallbacks
- `test_watch.py` — Watch mode incremental merge

---

## 📚 Documentation

| Document | Content |
|---|---|
| [docs/SOP.md](docs/SOP.md) | SOP V1.0 complete spec (15 sections) |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | 8-Phase architecture + data flow + decision diagrams |
| [docs/CLI_REFERENCE.md](docs/CLI_REFERENCE.md) | 11 parameters complete reference + 7 examples |
| [docs/EXAMPLES.md](docs/EXAMPLES.md) | 10 real-world use cases |
| [docs/TYpora_SETUP.md](docs/TYpora_SETUP.md) | Typora launcher script (WSL-specific) |

---

## ⚙️ Dependencies & Limitations

### Required Dependencies

| Dependency | Purpose | Required? |
|---|---|---|
| Python 3.10+ | Tool runtime | ✅ Yes |
| `gh` CLI (GitHub CLI) | Fetch Stars + description | ✅ Yes (unless `--skip-gh`) |
| `gh auth login` | GitHub authentication | ✅ Yes (same) |
| Typora | `--open` extension | ❌ Optional |

### Optional Dependencies

| Dependency | Purpose | Configuration |
|---|---|---|
| DeepSeek API key | `--llm` extension | env / `~/.hermes/.env` / source |
| `open_typora.sh` | `--open` extension | `~/.hermes/scripts/` |
| systemd / cron | Watch mode daemon | System-level |

### Limitations

| Limitation | Impact | Mitigation |
|---|---|---|
| LLM not connected to Hermes main model | Chinese quality relies on DeepSeek | Modify `gen_cn_desc_with_llm` `base_url` |
| Watch mode relies on WSL session lifetime | Process dies on WSL shutdown/restart | Use systemd/cron daemon |
| No "Stars change detection" | Same repo's Stars may differ between runs (7+ days apart) | Add `--cache` persistence |
| Slow for >10K entries | 8 repos = 14s, 100 repos ≈ 3min | Add concurrency |
| No icons / favicons | Chrome import shows text only | Out of SOP scope |

---

## 🤔 Why Bookmark Rename?

### Problem
You have bookmarks scattered across:
- 2 different browsers (Chrome, Edge, Firefox)
- Multiple export files (`bookmarks_2026_5_16.html`, `My Bookmarks.html`, etc.)
- Mixed states (some with Stars, some without Chinese descriptions)
- Inconsistent naming (`virattt/ai-hedge-fund` vs `virattt/ai-hedge-fund: An AI Hedge Fund Team`)

### Solution
One command: input all your messy HTML files, output a clean, standardized, Chrome-importable file with:
- ✅ Real GitHub Stars (fetched via `gh` CLI)
- ✅ LLM-generated Chinese descriptions
- ✅ Auto-categorized (3 default groups, or custom via `group_config.json`)
- ✅ Sorted by Stars (descending)
- ✅ Deduplicated

### Why "Bookmark Rename"?
The original tool (v1.0, May 2026) was a simple HTML renderer named after the original "bookmark rename" use case. v2.0 (June 2026) expanded it into a full organizer while keeping the name for continuity.

---

## 📦 Installation

### From source (current)

```bash
git clone <repo-url> bookmark_rename
cd bookmark_rename
pip install -e .  # editable install
bookmark-sop in.html -o out.html --llm
```

### From PyPI (planned)

```bash
pip install bookmark-sop
bookmark-sop in.html -o out.html --llm
```

---

## 📝 Version

- **v2.0** (2026-06-09) — 4 extensions + gh CLI hard constraint + LLM Chinese
- **v1.0** (2026-05-16) — Legacy (only HTML renderer)

## 📄 License

MIT

---

## 🙏 Acknowledgments

- Built for [SunnyWiki](https://example.com/sunnywiki) knowledge management system
- Inspired by the "My Bookmarks" bookmark organization use case
- Tested with real GitHub repos and DeepSeek API
