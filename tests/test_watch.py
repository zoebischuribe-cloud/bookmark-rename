"""test_watch.py - Watch 模式测试
测试：增量合并 + 多 HTML 落入
"""
import sys, os, time, shutil, subprocess
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

PROJ = Path(__file__).parent.parent
WATCH_DIR = Path('/tmp/bkmk_watch_test')
OUT = PROJ / 'examples' / 'output' / 'test_watch_out.html'

def test_watch_incremental():
    """Watch 模式：投入 2 个 HTML，应合并到 output"""
    shutil.rmtree(WATCH_DIR, ignore_errors=True)
    WATCH_DIR.mkdir()

    # 启动 watch（后台）
    proc = subprocess.Popen([
        'python3', str(PROJ / 'src' / 'bookmark_sop.py'),
        '--watch', str(WATCH_DIR),
        '-o', str(OUT),
        '--root', '💰 Watch Test',
        '--skip-gh',
        '--watch-interval', '1',
    ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    time.sleep(2)  # 等启动

    # 投入第 1 个
    (WATCH_DIR / 'b1.html').write_text('''<!DOCTYPE NETSCAPE-Bookmark-file-1>
<DL><p><DT><A HREF="https://github.com/virattt/ai-hedge-fund">x</A>
</DL><p>
''', encoding='utf-8')
    time.sleep(3)

    # 投入第 2 个
    (WATCH_DIR / 'b2.html').write_text('''<!DOCTYPE NETSCAPE-Bookmark-file-1>
<DL><p><DT><A HREF="https://github.com/tauricresearch/tradingagents">y</A>
</DL><p>
''', encoding='utf-8')
    time.sleep(3)

    # 停 watch
    proc.terminate()
    proc.communicate(timeout=5)

    # 验证产物
    assert OUT.exists(), "产物未生成"
    content = OUT.read_text(encoding='utf-8')
    assert 'virattt/ai-hedge-fund' in content
    assert 'tauricresearch/tradingagents' in content
    # 验证合并了 2 个（去重后 2 个）
    dl_count = content.count('<A HREF=')
    assert dl_count == 2, f"expected 2 entries, got {dl_count}"
    print(f"  ✅ Watch 模式：投入 2 个 HTML → 合并为 2 条")

if __name__ == '__main__':
    print("=== test_watch.py ===")
    test_watch_incremental()
    print("\n✅ 全部通过")
