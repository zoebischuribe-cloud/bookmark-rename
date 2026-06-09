# CLI Reference — 完整参数参考

## 用法

```bash
python3 src/bookmark_sop.py [inputs...] -o OUTPUT [OPTIONS]
```

## 参数表

| 参数 | 类型 | 必需 | 默认 | 说明 |
|---|---|---|---|---|
| `inputs` | 位置参数 (str) | ✅（非 watch）| — | 1+ 个源 HTML 路径 |
| `-o, --output` | str | ✅ | — | 输出 HTML 路径 |
| `--root` | str | ❌ | `💰 我的书签` | 一级根目录名 |
| `--group-config` | str | ❌ | None | 分组配置 JSON 路径 |
| `--skip-gh` | flag | ❌ | False | 跳过 GitHub API 拉 Stars |
| `--llm` | flag | ❌ | False | 调 LLM 生成中文描述 |
| `--open` | flag | ❌ | False | 写完用 Typora 打开 |
| `--type` | enum | ❌ | `all` | URL 类型过滤 |
| `--watch` | str | ❌ | None | 监听此目录 |
| `--watch-interval` | int | ❌ | 5 | Watch 检查间隔（秒）|
| `--gh-timeout` | int | ❌ | 15 | gh CLI 单仓超时（秒）|

## `--type` 取值

| 值 | 行为 |
|---|---|
| `all` | 处理所有 URL（默认）|
| `github` | 只处理 github.com 链接 |
| `web` | 只处理非 GitHub 非视频 |
| `video` | 只处理 youtube/bilibili/vimeo/youtu.be |

## 7 个示例

### 示例 1：基础用法

```bash
python3 src/bookmark_sop.py in.html -o out.html
```

### 示例 2：合并 2 个源

```bash
python3 src/bookmark_sop.py in1.html in2.html -o merged.html
```

### 示例 3：自定义根目录 + 分组

```bash
python3 src/bookmark_sop.py in.html -o out.html \
  --root "💰 My Bookmarks" \
  --group-config groups.json
```

### 示例 4：LLM 中文 + 自动打开

```bash
python3 src/bookmark_sop.py in.html -o out.html --llm --open
```

### 示例 5：纯离线（无 gh / 无 LLM）

```bash
python3 src/bookmark_sop.py in.html -o out.html --skip-gh
```

### 示例 6：混合源自动 3 分组

```bash
python3 src/bookmark_sop.py mixed.html -o out.html --type all
```

### 示例 7：Watch 模式

```bash
python3 src/bookmark_sop.py \
  --watch /tmp/inbox/ \
  -o /tmp/live.html \
  --llm --open \
  --watch-interval 10
```

## groups.json 格式

```json
{
  "groups": {
    "🤖 炒股 AI Agent": [
      "virattt/ai-hedge-fund",
      "tauricresearch/tradingagents",
      "HKUDS/AI-Trader"
    ],
    "💰 金融数据接口": [
      "OpenBB-finance/OpenBB",
      "akfamily/akshare",
      "ranaroussi/yfinance",
      "waditu/tushare"
    ]
  }
}
```

**未在 groups 列表中的仓库自动进 `📦 未分类`**。

## 退出码

| 退出码 | 含义 |
|---|---|
| 0 | 成功 |
| 1 | 通用错误（输入文件不存在 / assert 失败）|
| 2 | argparse 错误（参数错误）|

## 环境变量

| 变量 | 用途 |
|---|---|
| `DEEPSEEK_API_KEY` | DeepSeek API key（`--llm` 1 级 fallback）|
| `HERMES_LLM_KEY` | 备用 LLM key（`--llm` 2 级 fallback）|
