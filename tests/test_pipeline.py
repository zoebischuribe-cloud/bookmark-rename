"""test_pipeline.py - 端到端 Pipeline 测试
测试：解析 → 去重 → 拉 Stars → 排序 → 渲染 全流程
"""
import sys, os, subprocess
from pathlib import Path

# 强制 import 工具源码
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))
from bookmark_sop import (
    parse_bookmark_html, get_github_key, is_github_url,
    classify_url, parse_stars_str, fmt_stars,
    run_pipeline
)

PROJ = Path(__file__).parent.parent
INPUT_DIR = PROJ / 'examples' / 'input'
OUTPUT_DIR = PROJ / 'examples' / 'output'

def test_parse():
    """Phase 1：解析"""
    items = parse_bookmark_html(str(INPUT_DIR / 'sample1_github.html'))
    assert len(items) > 0
    assert all('url' in i and 'label' in i for i in items)
    print(f"  ✅ 解析 {len(items)} 条")
    return items

def test_github_key():
    """Phase 3：去重键"""
    assert get_github_key('https://github.com/virattt/ai-hedge-fund') == 'virattt/ai-hedge-fund'
    assert get_github_key('https://github.com/K-Dense-AI/scientific-agent-skills/tree/main/x') == 'K-Dense-AI/scientific-agent-skills'
    assert get_github_key('https://google.com') is None
    print("  ✅ owner/repo 键正确（含子路径截断）")

def test_classify():
    """Phase 2：类型识别"""
    assert classify_url('https://github.com/x/y') == 'github'
    assert classify_url('https://www.bilibili.com/video/BV1') == 'video'
    assert classify_url('https://huggingface.co/datasets/imdb') == 'web'
    print("  ✅ URL 类型识别正确（github/web/video）")

def test_stars_format():
    """Phase 4/5：Stars 格式化"""
    assert fmt_stars(84508) == '84.5k'
    assert fmt_stars(638) == '638'
    assert fmt_stars(1200000) == '1.2m'
    assert parse_stars_str('84.5k') == 84500.0
    print("  ✅ Stars 格式化与解析正确")

def test_pipeline_skip_gh():
    """端到端：skip_gh 模式"""
    OUTPUT_DIR.mkdir(exist_ok=True)
    out = OUTPUT_DIR / 'test_pipeline_out.html'
    result = run_pipeline(
        input_files=[str(INPUT_DIR / 'sample1_github.html'),
                     str(INPUT_DIR / 'sample2_default.html')],
        output_file=str(out),
        root_name='💰 Test',
        group_config=str(INPUT_DIR / 'groups.json'),
        skip_gh=True,
    )
    assert Path(out).exists()
    assert result['unique_count'] == 8, f"expected 8, got {result['unique_count']}"
    # 验证 HTML 结构
    content = out.read_text(encoding='utf-8')
    assert content.count('<DL><p>') == content.count('</DL><p>'), "DL 不平衡"
    assert content.startswith('<!DOCTYPE NETSCAPE-Bookmark-file-1>')
    print(f"  ✅ Pipeline skip_gh：{result['unique_count']} 条 → {out.name}")

if __name__ == '__main__':
    print("=== test_pipeline.py ===")
    test_parse()
    test_github_key()
    test_classify()
    test_stars_format()
    test_pipeline_skip_gh()
    print("\n✅ 全部通过")
