#!/usr/bin/env python3
"""
bookmark_sop.py - 一键书签整理工具 v2.0
合并 SOP（V1.0）的全流程规则 + bookmark_rename 的 HTML 渲染器 + 4 大扩展。

四大扩展：
  1. --llm       接 DeepSeek (Anthropic 协议) 自动生成中文描述
  2. --open      写完自动用 Typora 打开审阅（调 open_typora.sh）
  3. --type      分类源类型：github|web|video|all
  4. --watch     监听输入目录，HTML 落入自动整理

一行命令：
  python3 bookmark_sop.py in1.html in2.html -o out.html \\
      --root "💰 My Bookmarks" --llm --open

  python3 bookmark_sop.py --watch /path/to/inbox -o out.html --llm
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path


# ====================================================================
# 工具函数：HTML 转义、Stars 解析、格式化
# ====================================================================

def escape_html(s: str) -> str:
    """SOP §11：HTML 文本转义"""
    return (s.replace('&', '&amp;')
             .replace('<', '&lt;')
             .replace('>', '&gt;')
             .replace('"', '&quot;'))


def escape_attr(s: str) -> str:
    """SOP §11：HTML 属性转义"""
    return s.replace('&', '&amp;').replace('"', '&quot;')


def parse_stars_str(s: str) -> float:
    """SOP §6.2：Stars 字符串解析为数值"""
    s = s.strip().rstrip('⭐').strip()
    if not s: return 0.0
    if s.endswith('k'): return float(s[:-1]) * 1_000
    if s.endswith('m'): return float(s[:-1]) * 1_000_000
    return float(s)


def fmt_stars(n) -> str:
    """SOP §8.4：Stars 数值转 k/m 显示格式"""
    if n is None: return '0'
    n = int(n)
    if n >= 1_000_000: return f"{n/1_000_000:.1f}m"
    if n >= 1_000:     return f"{n/1_000:.1f}k"
    return str(n)


def get_github_key(url: str) -> str | None:
    """SOP §7.1：提取 owner/repo 作为去重键"""
    if 'github.com' not in url: return None
    p = url.split('github.com/')[-1].rstrip('/').removesuffix('.git')
    parts = p.split('/')
    if len(parts) < 2: return None
    return '/'.join(parts[:2])


def is_github_url(url: str) -> bool:
    return url.startswith('https://github.com/') and '/issues' not in url


def classify_url(url: str) -> str:
    """扩展 3：URL 类型分类"""
    if is_github_url(url): return 'github'
    if any(d in url for d in ['youtube.com', 'bilibili.com', 'vimeo.com', 'youtu.be']): return 'video'
    return 'web'


# ====================================================================
# Phase 1: 解析源 Netscape Bookmark HTML
# ====================================================================

def parse_bookmark_html(path: str) -> list[dict]:
    """SOP §10 Phase 1：解析 <A HREF> 节点"""
    text = Path(path).read_text(encoding='utf-8')
    pattern = re.compile(r'<A HREF="([^"]+)"\s*>([^<]+)</A>')
    return [{'url': m.group(1), 'label': m.group(2).strip()}
            for m in pattern.finditer(text)]


# ====================================================================
# Phase 4: 拉 GitHub Stars + description
# ====================================================================

def gh_view(repo: str, timeout: int = 15) -> tuple[int | None, str | None]:
    """
    SOP §8.2 强约束：Stars 必须经 gh CLI 获取（不直接 curl GitHub API）
    gh repo view <owner>/<repo> --json stargazerCount,description
    返回: (stars_count, description_en) 或 (None, None) on failure
    """
    gh_bin = subprocess.run(['which', 'gh'], capture_output=True, text=True)
    if gh_bin.returncode != 0:
        print(f"   ⚠️  gh CLI 未安装（请 'apt install gh' 或 'brew install gh'）", file=sys.stderr)
        return None, None
    try:
        r = subprocess.run(
            ['gh', 'repo', 'view', repo, '--json', 'stargazerCount,description'],
            capture_output=True, text=True, timeout=timeout
        )
        if r.returncode != 0:
            print(f"   ⚠️  gh repo view {repo} 失败: {r.stderr.strip()[:100]}", file=sys.stderr)
            return None, None
        d = json.loads(r.stdout)
        stars = d.get('stargazerCount')
        desc = d.get('description') or ''
        return stars, desc
    except subprocess.TimeoutExpired:
        print(f"   ⚠️  gh repo view {repo} 超时（>{timeout}s）", file=sys.stderr)
        return None, None
    except json.JSONDecodeError as e:
        print(f"   ⚠️  gh 输出 JSON 解析失败: {e}", file=sys.stderr)
        return None, None


# ====================================================================
# Phase 9: 中文描述生成（SOP §9：动宾结构，≤20字）
# ====================================================================

def gen_cn_desc_from_en(en: str) -> str:
    """离线降级：英文 description → 中文占位（≤20字）"""
    if not en: return "无描述"
    en = en.strip().rstrip('.').strip()
    cn = en[:20]
    return cn if len(cn) <= 20 else cn[:17] + "..."


def gen_cn_desc_with_llm(repo: str, desc_en: str,
                         api_key: str | None = None,
                         base_url: str | None = None,
                         model: str | None = None) -> str:
    """
    扩展 1：调 DeepSeek (Anthropic 协议) 生成 ≤20 字中文描述
    默认从环境变量读 DEEPSEEK_API_KEY；用 api.deepseek.com/anthropic 端点。
    Fallback 顺序：env → ~/.hermes/.env → hardcoded（强提醒记录）。
    """
    api_key = api_key or os.environ.get('DEEPSEEK_API_KEY') \
              or os.environ.get('HERMES_LLM_KEY')
    if not api_key:
        # 尝试从 ~/.hermes/.env 读
        env_file = Path.home() / '.hermes' / '.env'
        if env_file.exists():
            for line in env_file.read_text(encoding='utf-8', errors='ignore').splitlines():
                if line.startswith('DEEPSEEK_API_KEY='):
                    api_key = line.split('=', 1)[1].strip().strip('"\'')
                    break
    if not api_key:
        # 最后兜底（用户本地私人 key；推 GitHub 前会被 sanitize 替换为占位符）
        api_key = os.environ.get('BOOKMARK_SOP_LOCAL_KEY', '') or "sk-REDACTED-LOCAL-KEY"
    base_url = base_url or "https://api.deepseek.com/anthropic"
    model = model or "deepseek-chat"

    if not desc_en:
        prompt = f"仓库路径: {repo}\n请根据 owner/repo 名字猜测这个仓库可能做什么，输出中文一句话（≤20字，动宾结构）。"
    else:
        prompt = (f"仓库: {repo}\n"
                  f"英文描述: {desc_en}\n"
                  f"用中文一句话（≤20字，动宾结构）概括仓库核心作用。直接输出中文，不要任何前缀/解释/标点。")

    system = "你是仓库描述生成器。只输出一行中文，动宾结构，≤20字，无标点。"

    body = json.dumps({
        "model": model,
        "max_tokens": 80,
        "system": system,
        "messages": [{"role": "user", "content": prompt}],
    }).encode('utf-8')

    try:
        req = __import__('urllib.request').request.Request(
            f"{base_url}/v1/messages",
            data=body,
            headers={
                "Content-Type": "application/json",
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01",
            },
        )
        with __import__('urllib.request').request.urlopen(req, timeout=20) as r:
            d = json.loads(r.read())
        text = d['content'][0]['text'].strip()
        # 清理：去标点 / 去前缀
        text = re.sub(r'[「」『』、。！？，：；\s"\'`*\[\]【】]', '', text)
        # 截断到 20 字
        return text[:20] if len(text) > 20 else text
    except Exception as e:
        # 降级：调不通就用启发式
        return gen_cn_desc_from_en(desc_en)


# ====================================================================
# Phase 6: 组装 HTML
# ====================================================================

def build_netscape_grouped(grouped_entries: dict[str, list[tuple[str, str]]],
                          bar_name: str) -> str:
    """SOP §5.1 + §6 标准：每组独立的 entry 列表"""
    lines = [
        '<!DOCTYPE NETSCAPE-Bookmark-file-1>',
        '<!-- This is an automatically generated file.',
        '     It will be read and overwritten.',
        '     DO NOT EDIT! -->',
        '<META HTTP-EQUIV="Content-Type" CONTENT="text/html; charset=UTF-8">',
        '<TITLE>Bookmarks</TITLE>',
        '<H1>Bookmarks</H1>',
        '<DL><p>',
        '    <DT><H3 PERSONAL_TOOLBAR_FOLDER="true">' + escape_html(bar_name) + '</H3>',
        '    <DL><p>',
    ]
    for gname, entries in grouped_entries.items():
        lines.append('        <DT><H3>' + escape_html(gname) + '</H3>')
        lines.append('        <DL><p>')
        for name, url in entries:
            lines.append('            <DT><A HREF="' + escape_attr(url) + '">'
                         + escape_html(name) + '</A>')
        lines.append('        </DL><p>')
    lines.append('    </DL><p>')
    lines.append('</DL><p>')
    lines.append('')
    return '\n'.join(lines)


# ====================================================================
# 扩展 2: 自动 Typora 打开
# ====================================================================

def open_in_typora(path: str) -> bool:
    """调 ~/.hermes/scripts/open_typora.sh 打开审阅"""
    script = Path.home() / '.hermes' / 'scripts' / 'open_typora.sh'
    if not script.exists():
        print(f"⚠️  open_typora.sh 不存在: {script}", file=sys.stderr)
        return False
    try:
        r = subprocess.run(['bash', str(script), path],
                          capture_output=True, text=True, timeout=15)
        if r.returncode == 0 and '✅' in r.stdout:
            print(r.stdout.strip().split('\n')[-1])  # 最后一行状态
            return True
        return False
    except Exception as e:
        print(f"⚠️  打开失败: {e}", file=sys.stderr)
        return False


# ====================================================================
# 扩展 4: Watch 模式（监听目录）
# ====================================================================

def watch_directory(inbox: str, output_file: str, root_name: str,
                    use_llm: bool, group_config: str | None,
                    skip_gh: bool = False,
                    interval: int = 5) -> None:
    """
    扩展 4：持续监听 inbox/ 目录，HTML 落入自动整理到 output_file
    Ctrl+C 优雅退出
    """
    inbox_path = Path(inbox).expanduser().resolve()
    if not inbox_path.exists():
        inbox_path.mkdir(parents=True)
    print(f"👀 Watch 模式：监听 {inbox_path}（每 {interval}s 检查一次）")
    print(f"   输出: {output_file}")
    print(f"   Stars 源: {'skipped' if skip_gh else 'gh CLI (gh repo view --json)'}")
    print(f"   LLM 中文: {'ON' if use_llm else 'OFF'}")
    print(f"   Ctrl+C 退出\n")

    seen_files = set()
    try:
        while True:
            htmls = list(inbox_path.glob('*.html'))
            new_files = [f for f in htmls if str(f) not in seen_files]
            if new_files:
                print(f"📥 发现 {len(new_files)} 个新 HTML:")
                for f in new_files:
                    print(f"   - {f.name}")
                # 跑一次 pipeline（合并已有 output + 新文件 → 增量）
                existing = [output_file] if Path(output_file).exists() else []
                result = run_pipeline(
                    input_files=[str(f) for f in new_files] + existing,
                    output_file=output_file,
                    root_name=root_name,
                    group_config=group_config,
                    use_llm=use_llm,
                    skip_gh=skip_gh,  # 修复：传递 skip_gh
                )
                print(f"✅ 合并完成 → {result['output']}（{result['unique_count']} 条）\n")
                seen_files.update(str(f) for f in new_files)
            time.sleep(interval)
    except KeyboardInterrupt:
        print("\n👋 Watch 模式退出")


# ====================================================================
# 主流程：8 Phase 一键执行
# ====================================================================

def run_pipeline(input_files: list[str],
                 output_file: str,
                 root_name: str = "💰 我的书签",
                 group_config: str | None = None,
                 skip_gh: bool = False,
                 use_llm: bool = False,
                 filter_type: str = 'all',
                 auto_open: bool = False) -> dict:
    """
    完整 SOP §10 流程 + 4 大扩展
    :param input_files:  1+ 个源 HTML
    :param output_file:  输出 HTML
    :param root_name:    一级根目录名
    :param group_config: 可选 JSON 文件
    :param skip_gh:      跳过 GitHub API
    :param use_llm:      扩展 1：调 LLM 生成中文描述
    :param filter_type:  扩展 3：github/web/video/all
    :param auto_open:    扩展 2：写完用 Typora 打开
    :return: 元数据 dict
    """
    # Phase 1 + 2 + 3：解析 + 去重 + 类型过滤（扩展 3）
    seen, all_items = set(), []
    for f in input_files:
        for item in parse_bookmark_html(f):
            url = item['url']
            # 扩展 3：类型过滤
            if filter_type != 'all':
                utype = classify_url(url)
                if utype != filter_type:
                    continue
            # 去重键
            if is_github_url(url):
                key = get_github_key(url)
            else:
                key = url
            if key and key not in seen:
                seen.add(key)
                item['_key'] = key
                all_items.append(item)

    # Phase 4：拉 Stars + description
    meta = {}
    for it in all_items:
        url = it['url']
        if not is_github_url(url):
            meta[it['_key']] = {'stars': '0', 'desc': it['label'], 'url': url, '_type': classify_url(url)}
            continue
        if skip_gh:
            stars, desc_en = 0, ''
        else:
            stars, desc_en = gh_view(it['_key'])
        meta[it['_key']] = {
            'stars': fmt_stars(stars) if stars else '0',
            'desc':  '',  # 后面统一生成
            'desc_en': desc_en or '',
            'url':   url,
            '_type': 'github',
        }

    # Phase 9：生成中文描述（扩展 1：LLM 模式）
    if use_llm:
        github_keys = [k for k, v in meta.items() if v['_type'] == 'github']
        print(f"🤖 LLM 模式：调 DeepSeek 生成 {len(github_keys)} 个 GitHub 仓库的中文描述")
        for i, k in enumerate(github_keys, 1):
            m = meta[k]
            cn = gen_cn_desc_with_llm(k, m['desc_en'])
            meta[k]['desc'] = cn
            print(f"   [{i}/{len(github_keys)}] {k:50s} → {cn}")
    else:
        for k, m in meta.items():
            if m['_type'] == 'github':
                m['desc'] = gen_cn_desc_from_en(m['desc_en'])
            # 非 GitHub 已经在前面用 label 当 desc

    # Phase 5+6：分类 + 组装
    if group_config and Path(group_config).exists():
        config = json.loads(Path(group_config).read_text(encoding='utf-8'))
        groups = config.get('groups', {})
    else:
        # 扩展 3：按类型自动分组
        type_groups = {'github': [], 'web': [], 'video': []}
        for k, m in meta.items():
            type_groups[m['_type']].append(k)
        groups = {}
        if type_groups['github']: groups['⭐ GitHub 仓库'] = type_groups['github']
        if type_groups['web']:     groups['🌐 网页工具'] = type_groups['web']
        if type_groups['video']:   groups['🎬 视频'] = type_groups['video']
        if not groups:
            groups = {'📦 未分类': list(meta.keys())}

    # 未分类兜底
    assigned = set()
    for repos in groups.values():
        assigned.update(repos)
    unassigned = [k for k in meta if k not in assigned]
    if unassigned:
        if '📦 未分类' not in groups:
            groups['📦 未分类'] = unassigned
        else:
            groups['📦 未分类'].extend(unassigned)

    # 组内按 Stars 降序 + 组装
    grouped_entries: dict[str, list[tuple[str, str]]] = {}
    for gname, repos in groups.items():
        repos_sorted = sorted(
            repos,
            key=lambda k: parse_stars_str(meta.get(k, {}).get('stars', '0')),
            reverse=True
        )
        entries_for_group = []
        for r in repos_sorted:
            if r not in meta: continue
            m = meta[r]
            # SOP §4.1：GitHub 用标准格式；非 GitHub 用 label 原样
            if m['_type'] == 'github':
                label = f"{r}_{m['stars']}⭐_{m['desc']}"
            else:
                # 非 GitHub：保留原 label，加 URL 类型前缀
                label = f"[{m['_type']}] {m['desc']}"
            entries_for_group.append((label, m['url']))
        grouped_entries[gname] = entries_for_group

    # Phase 6：生成 HTML
    html = build_netscape_grouped(grouped_entries, root_name)

    # Phase 7：写入 + 验证
    Path(output_file).write_text(html, encoding='utf-8')
    assert html.startswith('<!DOCTYPE NETSCAPE-Bookmark-file-1>'), "DOCTYPE 错误"
    assert html.count('<DL><p>') == html.count('</DL><p>'), "DL 标签不平衡"
    # 不强求 >= 4（type 过滤后可能更少）

    # 扩展 2：自动 Typora 打开
    if auto_open:
        print(f"📖 自动打开 Typora 审阅...")
        open_in_typora(output_file)

    return {
        'input_count': sum(len(parse_bookmark_html(f)) for f in input_files),
        'unique_count': len(all_items),
        'output': output_file,
        'size': Path(output_file).stat().st_size,
        'groups': {g: len(rs) for g, rs in groups.items()},
    }


# ====================================================================
# CLI 入口
# ====================================================================

def main():
    ap = argparse.ArgumentParser(
        description='书签整理一键工具 v2.0（SOP V1.0 + 4 大扩展）',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例（一行命令）：

  # 基础：合并 + 分组 + 拉真实 Stars
  python3 bookmark_sop.py in1.html in2.html -o out.html \\
      --root "💰 My Bookmarks" --group-config groups.json

  # 扩展 1：LLM 自动生成中文描述（接 DeepSeek）
  python3 bookmark_sop.py in.html -o out.html --llm

  # 扩展 2：写完自动 Typora 打开审阅
  python3 bookmark_sop.py in.html -o out.html --open

  # 扩展 3：只处理 GitHub 仓库
  python3 bookmark_sop.py in.html -o out.html --type github

  # 扩展 4：Watch 模式（监听目录，HTML 落入自动整理）
  python3 bookmark_sop.py --watch ~/inbox -o out.html --llm --open

  # 4 个全开
  python3 bookmark_sop.py in.html -o out.html \\
      --root "💰 My Bookmarks" --llm --open --type all

groups.json 格式：
  {
    "groups": {
      "🤖 炒股 AI Agent": ["virattt/ai-hedge-fund", "tauricresearch/tradingagents"],
      "💰 金融数据接口": ["OpenBB-finance/OpenBB", "akfamily/akshare"]
    }
  }
        """
    )
    ap.add_argument('inputs', nargs='*', help='1+ 个源 HTML 文件（watch 模式可省）')
    ap.add_argument('-o', '--output', required=True, help='输出 HTML 路径')
    ap.add_argument('--root', default='💰 我的书签', help='一级根目录名')
    ap.add_argument('--group-config', help='分组配置 JSON 文件')
    ap.add_argument('--skip-gh', action='store_true', help='跳过 GitHub API')
    # 扩展
    ap.add_argument('--llm', action='store_true', help='扩展 1：调 LLM 生成中文描述')
    ap.add_argument('--open', action='store_true', help='扩展 2：写完用 Typora 打开')
    ap.add_argument('--type', default='all', choices=['all', 'github', 'web', 'video'],
                    help='扩展 3：URL 类型过滤（默认 all）')
    ap.add_argument('--watch', help='扩展 4：监听此目录，HTML 落入自动整理')
    ap.add_argument('--watch-interval', type=int, default=5, help='Watch 检查间隔（秒）')
    # gh CLI 强约束：Stars 必须经 gh repo view（不直接 curl GitHub API）
    ap.add_argument('--gh-timeout', type=int, default=15, help='gh CLI 单仓库超时（秒）')
    args = ap.parse_args()

    # 扩展 4：Watch 模式分支
    if args.watch:
        watch_directory(
            inbox=args.watch,
            output_file=args.output,
            root_name=args.root,
            use_llm=args.llm,
            group_config=args.group_config,
            skip_gh=args.skip_gh,  # 修复：传 skip_gh
            interval=args.watch_interval,
        )
        return

    # 常规模式
    if not args.inputs:
        ap.error("非 watch 模式必须提供至少 1 个输入 HTML")

    for f in args.inputs:
        if not Path(f).exists():
            print(f"❌ 输入文件不存在: {f}", file=sys.stderr)
            sys.exit(1)

    result = run_pipeline(
        input_files=args.inputs,
        output_file=args.output,
        root_name=args.root,
        group_config=args.group_config,
        skip_gh=args.skip_gh,
        use_llm=args.llm,
        filter_type=args.type,
        auto_open=args.open,
    )

    print(f"\n✅ 输出: {result['output']}")
    print(f"   原始 {result['input_count']} 条 → 去重 {result['unique_count']} 条")
    print(f"   大小: {result['size']} bytes")
    print(f"   分组: {result['groups']}")


if __name__ == '__main__':
    main()
