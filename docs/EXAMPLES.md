# Examples — 10 个真实使用案例

## 案例 1：合并 2 个 GitHub 源（10 → 8 条，3 分组，LLM 中文）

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
- 10 → 8 条
- 3 分组：🤖 炒股 AI Agent (3) / 💰 金融数据接口 (4) / 📦 未分类 (1)
- 每条含真实 Stars + LLM 生成的中文

## 案例 2：学术资源（科研 Skill 合集）

```bash
# 第一步：准备 groups.json
cat > /tmp/academic_groups.json <<'JSON'
{
  "groups": {
    "🧬 生命科学 Agent": [
      "K-Dense-AI/scientific-agent-skills",
      "SakanaAI/AI-Scientist",
      "aiming-lab/AutoResearchClaw"
    ],
    "🔬 深度研究": [
      "dzhng/deep-research",
      "Imbad0202/academic-research-skills"
    ]
  }
}
JSON

# 第二步：跑
python3 src/bookmark_sop.py \
  academic_bookmarks.html \
  -o academic.html \
  --root "🎓 学术资源" \
  --group-config /tmp/academic_groups.json \
  --llm
```

## 案例 3：可视化工具合集

```bash
python3 src/bookmark_sop.py \
  visualization_bookmarks.html \
  -o visualization.html \
  --root "📊 可视化" \
  --llm --open
```

## 案例 4：混合 GitHub + 网页 + 视频（自动 3 分组）

```bash
python3 src/bookmark_sop.py \
  examples/input/mixed.html \
  -o examples/output/out_mixed.html \
  --root "💰 学术资源" \
  --type all
```

**结果**：自动分 `⭐ GitHub 仓库` / `🌐 网页工具` / `🎬 视频` 3 组。

## 案例 5：纯离线（无 gh / 无 LLM，CI/CD 友好）

```bash
python3 src/bookmark_sop.py in.html -o out.html --skip-gh
```

**结果**：Stars=0，描述=英文前 20 字。

## 案例 6：只提取 GitHub 仓库

```bash
python3 src/bookmark_sop.py mixed.html -o github_only.html --type github --skip-gh
```

## 案例 7：批量处理整个目录

```bash
# Bash 一行：合并目录下所有 HTML
python3 src/bookmark_sop.py ~/Downloads/*.html -o all_merged.html --llm

# PowerShell 同效
python3 src/bookmark_sop.py (Get-ChildItem ~/Downloads/*.html) -o all_merged.html --llm
```

## 案例 8：监听 inbox 实时整理

```bash
mkdir -p /tmp/inbox
nohup python3 src/bookmark_sop.py \
  --watch /tmp/inbox/ \
  -o /tmp/live.html \
  --root "💰 Live" \
  --llm --open \
  --watch-interval 10 \
  > ~/.hermes/logs/bookmark_watch.log 2>&1 &

# 任何 HTML 丢进 /tmp/inbox/ → 10s 内自动整理 + Typora 打开
cp anywhere.html /tmp/inbox/test.html
```

## 案例 9：cron 定时（每 5 分钟扫一次）

```bash
# crontab -e
*/5 * * * * /usr/bin/python3 /path/to/bookmark_rename/src/bookmark_sop.py \
  /path/to/inbox/*.html \
  -o /path/to/bookmarks_live.html \
  --root "💰 My Bookmarks" --llm \
  >> ~/.hermes/logs/bookmark_cron.log 2>&1
```

## 案例 10：调 LLM 但跳过 gh（无 gh 环境）

```bash
python3 src/bookmark_sop.py in.html -o out.html --skip-gh --llm
```

**说明**：`--llm` 仍可工作（仅基于仓库名 + 用户给的英文描述生成中文）。
**注意**：没有 gh 就没有真实 Stars，会显示 `0⭐`。
