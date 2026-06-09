# Changelog

## v2.0 (2026-06-09) — 完整独立项目化

### 新增
- 项目化目录结构（src/ tests/ docs/ examples/）
- 4 大扩展：LLM 中文 / 自动 Typora 打开 / 类型过滤 / Watch 守护
- gh CLI 强约束（不直 curl GitHub API）
- 5 个测试文件（pipeline/render/gh/llm/watch）
- 5 个文档（README/SOP/ARCHITECTURE/CLI/EXAMPLES/TYpora）
- LLM API Key 4 级 fallback

### 修复
- Watch 模式 skip_gh 参数透传
- 类型过滤后条目数过少不再 assert 失败
- build_netscape_grouped 每组独立 entry（旧版 entry 全堆最后 folder 的 bug）

### 保留
- SOP V1.0 19 节规范（铁律）
- 8 Phase Pipeline 架构
- Netscape Bookmark File Format 渲染器

## v1.0 (2026-05-16) — 旧版

- 仅 HTML 渲染器（无 Stars 拉取 / 无去重 / 无排序 / 无分类 / 无描述生成）
- 文件：`自己开发的使用工具/bookmark_rename/test_format.py` `test_clone.py`
- 已在 v2.0 中被整合并升级

## 历史

- **2026-05-16** — v1.0 首次创建（旧 bookmark_rename 目录）
- **2026-06-09** — v2.0 项目化（当前版本）
