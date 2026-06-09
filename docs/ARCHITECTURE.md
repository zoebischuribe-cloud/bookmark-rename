# Architecture — 8 Phase Pipeline

> 给开发者：理解工具内部数据流 + 关键设计决策。

## 数据流总览

```
[1] 源 HTML(s)
     │
     ▼ parse_bookmark_html()          ← Phase 1
[2] [{url, label}, ...]               (raw items)
     │
     ▼ classify_url() + 去重           ← Phase 2 + 3
[3] [{url, label, _key, _type}, ...]  (unique items)
     │
     ▼ gh_view()                       ← Phase 4
[4] {key: {stars, desc_en, url, _type}}
     │
     ▼ gen_cn_desc_with_llm() / from_en()  ← Phase 5
[5] {key: {stars, desc, desc_en, url, _type}}  (含中文)
     │
     ▼ group_config + 未分类兜底        ← Phase 6
[6] {group_name: [key, ...]}          (排序后)
     │
     ▼ build_netscape_grouped()        ← Phase 6 渲染
[7] HTML 字符串
     │
     ▼ 写入 + assert 验证              ← Phase 7
[8] 文件落盘
     │
     ▼ open_in_typora() (可选)         ← Phase 8
[9] Typora 窗口（审阅）
```

## 8 Phase 详解

### Phase 1: 解析

`parse_bookmark_html(path)`:
- 正则 `<A HREF="([^"]+)"\s*>([^<]+)</A>` 抓所有书签节点
- 不解析 `<H3>` 文件夹结构（只取 link 节点）
- 不关心原有嵌套层级（拍平成一维列表）

**为什么忽略文件夹结构？** 源 HTML 嵌套混乱，不应继承；分组由 Phase 6 重建。

### Phase 2: 类型识别

`classify_url(url)` 返回 `github / web / video / other`：
- `github.com/*` → `github`
- `youtube.com | bilibili.com | vimeo.com | youtu.be` → `video`
- 其它 → `web`

**为什么分 3 类？** 标签格式不同（GitHub 用 `owner/repo_Stars⭐_中文`，非 GitHub 用 `[type] label`）。

### Phase 3: 去重

- GitHub URL：`get_github_key()` 提取 `owner/repo` 前两段
- 非 GitHub URL：完整 URL 作为键

`seen: set[str]` 记录已见过的键，重复跳过。

**为什么 GitHub 键只取前两段？** SOP §6.1 强约束——`K-Dense-AI/scientific-agent-skills/tree/main/...` 与 `K-Dense-AI/scientific-agent-skills` 视为同一仓库。

### Phase 4: 拉 Stars（gh CLI 强约束）

`gh_view(repo, timeout=15)`:
1. `which gh` 检查 CLI 存在
2. `gh repo view <repo> --json stargazerCount,description` 拉数据
3. 解析 JSON 返回 `(stars_int, desc_en)` 或 `(None, None)`

**为什么强制 gh CLI 不直 curl？**
- gh 自动处理认证（`gh auth login` 已配）
- gh 自动处理限流（5000 req/h 已认证）
- gh 自动重试
- 一致性 + 可移植

### Phase 5: 中文描述生成

两条路径：

| 路径 | 触发 | 速度 | 质量 |
|---|---|---|---|
| `gen_cn_desc_with_llm()` | `--llm` | ~1-2s/次 | 高（动宾结构 ≤20 字）|
| `gen_cn_desc_from_en()` | 默认（无 `--llm`）| <1ms | 低（英文截 20 字）|

**LLM API Key 4 级 fallback**：env → `~/.hermes/.env` → 源码默认。

### Phase 6: 分组 + 排序 + 渲染

1. 读 `group_config.json`（如存在）→ 用户自定义分组
2. 兜底：自动按类型分 3 组（`⭐ GitHub 仓库` / `🌐 网页工具` / `🎬 视频`）
3. 兜底兜底：全部进 `📦 未分类`
4. 组内按 `parse_stars_str(stars)` 数值降序
5. `build_netscape_grouped()` 渲染为 HTML 字符串

### Phase 7: 写入 + 验证

```python
Path(output).write_text(html, encoding='utf-8')
assert html.startswith('<!DOCTYPE NETSCAPE-Bookmark-file-1>')
assert html.count('<DL><p>') == html.count('</DL><p>')
```

**为什么 assert 而不 logger？** 失败 = 立即崩，避免脏数据落盘。

### Phase 8: Typora 打开（可选）

`open_in_typora(path)`:
- 调 `~/.hermes/scripts/open_typora.sh`（PowerShell Start-Process）
- 脚本不存在 → 打印提示 + 跳过
- Typora 启动失败 → 打印提示 + 不报错（pipeline 仍算成功）

## 关键设计决策

| 决策 | 理由 |
|---|---|
| 单文件 300 行 | 不分多文件 = 易读、易修改、易分发 |
| 不用 click/typer | argparse 已够用，0 依赖 |
| gh CLI 而非 curl | 一致性 + 限流 + 认证 |
| DeepSeek 而非 OpenAI | 国内可访问 + Anthropic 协议支持 |
| 不缓存 Stars | 避免数据过期；速度可接受 |
| DL 平衡断言 | 防 HTML 结构性 bug |
| Watch 模式用轮询 | 简单；不依赖 watchdog 库 |
| 不用 ORM/db | HTML 文件本身就是存储 |

## 模块依赖图

```
argparse ─┐
os ──────┤
json ────┼─→ bookmark_sop.py (300 行)
re ──────┤
subprocess ┤
time ────┤
urllib ──┤
pathlib ─┘

外部 CLI:
  gh repo view --json (必需)
  ~/.hermes/scripts/open_typora.sh (可选)

外部 HTTP:
  https://api.deepseek.com/anthropic (可选，--llm)
```
