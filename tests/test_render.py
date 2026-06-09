"""test_render.py - HTML 渲染器单元测试
测试：build_netscape_grouped 输出符合 Netscape 规范
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))
from bookmark_sop import build_netscape_grouped, escape_html, escape_attr

def test_escape():
    assert escape_html('a & b < c > d "e"') == 'a &amp; b &lt; c &gt; d &quot;e&quot;'
    assert escape_attr('a&b"c') == 'a&amp;b&quot;c'
    print("  ✅ HTML 转义正确")

def test_render_basic():
    grouped = {
        '🤖 AI Agent': [('test/repo_84.5k⭐_测试', 'https://github.com/test/repo')],
        '💰 数据': [('data/repo_1.2k⭐_数据接口', 'https://github.com/data/repo')],
    }
    html = build_netscape_grouped(grouped, '💰 Root')
    assert html.startswith('<!DOCTYPE NETSCAPE-Bookmark-file-1>')
    assert 'PERSONAL_TOOLBAR_FOLDER="true"' in html
    assert '💰 Root' in html
    assert '🤖 AI Agent' in html
    assert '💰 数据' in html
    assert html.count('<DL><p>') == html.count('</DL><p>'), "DL 标签不平衡"
    print("  ✅ 基础渲染：DOCTYPE + 工具栏标志 + 2 分组 + DL 平衡")

def test_render_empty():
    html = build_netscape_grouped({}, '💰 Root')
    assert html.count('<DL><p>') == html.count('</DL><p>')
    print("  ✅ 空分组渲染不崩")

def test_render_nested_escape():
    """特殊字符在 label/URL 中"""
    grouped = {
        '测试组': [('a&b<c>测试', 'https://github.com/x?a=1&b=2')],
    }
    html = build_netscape_grouped(grouped, '💰 Root')
    assert 'a&amp;b&lt;c&gt;测试' in html
    assert 'a=1&amp;b=2' in html
    print("  ✅ 特殊字符转义正确")

if __name__ == '__main__':
    print("=== test_render.py ===")
    test_escape()
    test_render_basic()
    test_render_empty()
    test_render_nested_escape()
    print("\n✅ 全部通过")
