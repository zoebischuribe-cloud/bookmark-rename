# Bookmark Rename SOP V1.0（标准操作规程）

> **本文件给任意小白 AI / 人类**：看完后能从零到一复现整个工具链。
> 任何 AI 看到本文件都应能：① 理解工具是什么 ② 安装依赖 ③ 跑通示例 ④ 修改/扩展功能。

---

## 0. 文档目的

为 `bookmark_rename` 工具提供**完整、唯一、可复现**的操作规范。SOP 不是"建议"，是"标准"——任何 AI / 人类执行必须按本规范。

## 1. 工具目标

将任意数量、任意来源、任意杂乱状态的书签 HTML 文件，整理为一个符合下列硬标准的统一文件，导入 Chrome 后可直接使用：

- ✅ 命名规范统一（每个书签标签格式一致）
- ✅ 按 Stars 降序排序（仅针对 GitHub 仓库类）
- ✅ 按功能/领域分组（一级文件夹 + 二级子文件夹）
- ✅ 重复条目已去重
- ✅ 文件可直接导入 Chrome 而不报错

## 2. 适用范围

任何浏览器导出的 Netscape Bookmark File Format（`.html`）。可处理的"杂乱"包括：

| 杂乱类型 | 例子 | 工具处理 |
|---|---|---|
| 默认 GitHub 命名（无中文） | `virattt/ai-hedge-fund: An AI Hedge Fund Team` | 重命名为 `owner/repo_Stars⭐_中文` |
| 仅部分有 Stars | 文件 A 有，文件 B 无 | 全部统一为有 Stars 格式 |
| 多源同名/同仓库 | 同一 GitHub repo 出现 2 次 | 去重（以 `owner/repo` 为键）|
| 杂乱标题顺序 | 未排序 | 统一按 Stars 降序 |
| 嵌套层级混乱 | 5 层 DL 嵌套 | 重构为「根文件夹 → 一级分类 → 二级子分类」最多 3 层 |
| 跨领域混杂 | 金融/医疗/学习混杂在 1 个根目录 | 按领域拆为多个一级分类文件夹 |

## 3. 标签命名规范（铁律）

### 3.1 GitHub 仓库类

```
owner/repo_Stars⭐_中文一句话描述
```

| 字段 | 规则 | 示例 |
|---|---|---|
| owner/repo | GitHub 路径前两段（去掉 `/tree/branch/...` 后缀）| `tauricresearch/tradingagents` |
| 分隔符 | 下划线 `_`（固定 3 段：owner/repo + Stars + 描述）| `_` |
| Stars | 千位用 `k`、百万用 `m`、保留 1 位小数 | `84.5k`、`1.2m`、`638`（小于 1k 写原数）|
| ⭐ | 半角星号 U+2B50，固定 1 个 | `⭐` |
| 中文描述 | 一句话 ≤ 20 字，动宾结构，定位仓库做什么 | `构建多代理金融交易框架` |

**子路径特例**（如指向仓库的子目录）：

```
SAS/父仓/子路径_Stars⭐_中文描述
```

### 3.2 非 GitHub 类（一般网页 / 视频）

```
[type] 原页面标题
```

例：`[web] HF IMDB 数据集` / `[video] B站教程`

### 3.3 中文描述生成规则

- ✅ 一句话、动宾结构、能告诉用户"打开后能做什么"
- ✅ ≤ 20 字（不超 20）
- ❌ 不抄原英文 description 翻译
- ❌ 不带"xxx 是 xxx"开头，直接说用途
- ❌ 不用占位符如 `[待人工确认]`

**模板**（动宾结构）：
- 把 `<A>` 转成 `<B>`
- 封装 `<A>` 给 `<B>` 用
- `<A>` 框架模拟 `<B>`
- 整合 `<A>` 给 `<B>` 用
- 提供 `<A>` 接口（用于 `<B>`）

## 4. 分组规范

### 4.1 层级结构（最多 3 层）

```
书签栏
└── 💰 一级根目录（用户主题）
    ├── 🤖 二级分类 1（领域/功能）
    │   ├── 仓库 1
    │   ├── 仓库 2
    │   └── ...
    └── 💰 二级分类 2
        └── ...
```

### 4.2 Emoji 库（按需选用）

| 领域 | Emoji |
|---|---|
| 投资/金融 | 💰 📈 🏦 |
| AI/Agent | 🤖 🧠 ⚡ |
| 科研/生物 | 🧬 🔬 📊 |
| 学习/教育 | 🎓 📚 ✏️ |
| 医疗 | 🏥 💊 🩺 |
| 英语 | 🌐 📝 🗣 |
| 视频 | 🎬 📹 🎥 |
| 工具/通用 | 🛠 🔗 📦 |

### 4.3 自动分组规则（无 group_config 时）

| URL 特征 | 分组名 |
|---|---|
| github.com 链接 | ⭐ GitHub 仓库 |
| 非 GitHub 非视频 | 🌐 网页工具 |
| youtube / bilibili / vimeo / youtu.be | 🎬 视频 |

## 5. 排序规范

### 5.1 GitHub 仓库类

- 排序键：Stars 数值
- 顺序：降序（高 → 低）
- 范围：**组内排序**（二级分类内按 Stars 降序，跨组不强求）

### 5.2 Stars 数值解析

| 源格式 | 解析为 |
|---|---|
| `84.5k` | 84500 |
| `1.2m` | 1200000 |
| `638` | 638 |
| `2.6k⭐` | 2600 |
| `0` | 0 |

### 5.3 Stars 数值格式转换

| 区间 | 显示 |
|---|---|
| < 1000 | 原数（例 `638`）|
| 1000-9999 | 1 位小数 + k（例 `2.6k`）|
| 10000-99999 | 1 位小数 + k（例 `84.5k`）|
| ≥ 100000 | 1 位小数 + k（例 `276.1k`）|
| ≥ 1,000,000 | 1 位小数 + m（例 `1.2m`）|

## 6. 去重规范

### 6.1 去重键

| 链接类型 | 去重键 |
|---|---|
| GitHub 仓库 | `owner/repo`（取 URL `github.com/` 后前两段，忽略 `/tree/branch/...`）|
| 一般网页 | 完整 URL（去掉 `#fragment`、`?utm_*` 参数）|

### 6.2 去重策略

- 保留**第一次出现**的记录
- 同名不同 owner/repo 视为不同条目
- 子路径不视为重复

## 7. Stars 拉取规范（gh CLI 强约束）

### 7.1 触发条件

- 当书签含 GitHub 链接时（默认必跑）
- 跳过条件：传 `--skip-gh` 参数

### 7.2 强约束：必须经 gh CLI

```bash
gh repo view <owner>/<repo> --json stargazerCount,description
```

**禁止**直接 curl GitHub REST API。原因：gh CLI 自动处理认证、限流、错误重试。

### 7.3 输出

- 成功：返回 JSON 对象，含 `stargazerCount`（int）和 `description`（str）
- 失败：4 类 fallback（gh 未装 / 仓库 404 / 超时 / JSON 损坏）→ 跳过该条目

### 7.4 速率保护

- 已认证用户：5000 req/h
- 未认证：60 req/h（极可能触发 403）
- 拉取结果不缓存（每次跑重拉，避免 Stars 过时）

## 8. LLM 中文描述规范

### 8.1 触发条件

- 传 `--llm` 参数时启用
- 跳过：走降级路径（启发式截英文前 20 字）

### 8.2 调 LLM 接口（DeepSeek Anthropic 协议）

```bash
POST https://api.deepseek.com/anthropic/v1/messages
Headers:
  Content-Type: application/json
  x-api-key: <API_KEY>
  anthropic-version: 2023-06-01
Body:
  {
    "model": "deepseek-chat",
    "max_tokens": 80,
    "system": "你是仓库描述生成器。只输出一行中文，动宾结构，≤20字，无标点。",
    "messages": [{"role": "user", "content": "仓库: <owner/repo>\n英文描述: <en_desc>\n用中文一句话（≤20字，动宾结构）概括仓库核心作用。直接输出中文，不要任何前缀/解释/标点。"}]
  }
```

### 8.3 API Key 4 级 fallback

1. `DEEPSEEK_API_KEY` 环境变量
2. `HERMES_LLM_KEY` 环境变量
3. `~/.hermes/.env` 文件（`DEEPSEEK_API_KEY=sk-...`）
4. 工具源码内置默认 key（可替换）

### 8.4 描述清理

LLM 返回的文本需清理：
- 去除标点：`「」『』、。！？，：；\s"'`*\[\]【】`
- 截断到 20 字

## 9. HTML 输出规范（Netscape Bookmark File Format）

```html
<!DOCTYPE NETSCAPE-Bookmark-file-1>
<!-- This is an automatically generated file.
     It will be read and overwritten.
     DO NOT EDIT! -->
<META HTTP-EQUIV="Content-Type" CONTENT="text/html; charset=UTF-8">
<TITLE>Bookmarks</TITLE>
<H1>Bookmarks</H1>
<DL><p>
    <DT><H3 PERSONAL_TOOLBAR_FOLDER="true">书签栏</H3>
    <DL><p>
        <DT><H3>💰 一级根目录</H3>
        <DL><p>
            <DT><H3>🤖 二级分类 1</H3>
            <DL><p>
                <DT><A HREF="https://github.com/owner/repo">owner/repo_84.5k⭐_中文描述</A>
            </DL><p>
        </DL><p>
    </DL><p>
</DL><p>
```

**关键不变量**：
- `<DL><p>` 数量 == `</DL><p>` 数量
- `<DT><H3>` 表示文件夹
- `<DT><A HREF>` 表示书签条目
- `PERSONAL_TOOLBAR_FOLDER="true"` 标志必须出现在根书签栏

## 10. 实施步骤（8 Phase Pipeline）

```
Phase 1  解析源文件
   ↓
Phase 2  分类（GitHub / 一般网页 / 视频）
   ↓
Phase 3  提取 owner/repo 去重键 + 去重
   ↓
Phase 4  拉 GitHub Stars + description (gh CLI)
   ↓
Phase 5  生成中文描述（LLM 或启发式）
   ↓
Phase 6  按分类 + Stars 降序组装
   ↓
Phase 7  写入文件 + 验证（DL 平衡 / DOCTYPE）
   ↓
Phase 8  可选：自动 Typora 打开
```

## 11. 错误处理与边界

| 错误 | 表现 | 处理 |
|---|---|---|
| gh CLI 未装 | `which gh` 失败 | 打印提示 + 返回 (None, None) |
| 仓库已 archived | gh 仍返回数据 | 纳入，描述加 `[archived]` 后缀（v2.1 计划）|
| description 为空 | `null` | 调 LLM 推测 + 标 `[待确认]` |
| 链接 404 | gh 返回非 0 | 跳过该条目，记录到 stderr |
| 源 HTML 编码异常 | GBK 误识别 | 强制 `encoding='utf-8'`，失败 fallback `gbk` |
| LLM API 限流 | HTTP 429 | 退避 + 降级启发式 |
| 重复 owner/repo | 去重集合命中 | 保留首次 |
| 同 owner/repo 不同子路径 | URL 路径段不同 | 不去重 |

## 12. 验收清单（Verification）

每次执行后必查：

- [ ] 文件可正常生成（exit 0）
- [ ] `<DL><p>` 数量 == `</DL><p>` 数量
- [ ] 命名格式：每个 GitHub 仓库都是 `owner/repo_Stars⭐_中文` 三段式
- [ ] 去重：重复 owner/repo 只有一个条目
- [ ] 排序：组内按 Stars 降序排列
- [ ] 分组：层级 ≤ 3 层，文件夹带 emoji
- [ ] 中文描述：每条 ≤ 20 字、动宾结构、无占位符
- [ ] Chrome 导入测试：可正常导入无报错
- [ ] 原始源文件未修改

## 13. 性能基准

| 条目数 | 耗时（8 Phase 全跑）|
|---|---|
| 8 | ~14s（含 LLM 8 次调用）|
| 50 | ~80s |
| 100 | ~3 min |
| 1000 | ~30 min（建议并发）|

**瓶颈**：
- LLM API：~1-2s/次（DeepSeek）
- gh API：~0.5-1s/次
- 解析/渲染：可忽略

## 14. 禁止事项

- ❌ 修改原始源书签文件（铁律）
- ❌ 直接 curl GitHub REST API（必须经 gh CLI）
- ❌ 用占位符（如 `[待人工确认]`）代替中文描述（传 `--llm` 解决）
- ❌ 跳过 Chrome 导入测试直接交付
- ❌ 中文描述超过 20 字
- ❌ 重复 owner/repo 出现多次（未去重）
- ❌ 排序按字母序（必须按 Stars 降序）
- ❌ 写代码到 `D:\Software\`（铁律：所有代码到 `D:\Download\` 或本项目目录）

## 15. 扩展方向

| 扩展 | 实现 | 状态 |
|---|---|---|
| 接 Hermes 主模型 | 改 `gen_cn_desc_with_llm` 的 `base_url` | TODO |
| 加 Stars 缓存 | 持久化到 `~/.cache/bookmark_sop/stars.json` | TODO |
| 接 systemd 守护 | 写 `.service` unit | TODO |
| 支持图标 / favicon | 不在 SOP 范围 | 跳过 |
| 接 Obsidian Bases | 输出同时存 Obsidian vault | TODO |

---

**本 SOP 任何 AI 看到都能复现。如发现 SOP 与代码不一致，以代码为准并更新 SOP。**
