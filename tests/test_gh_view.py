"""test_gh_view.py - gh CLI 集成测试
测试：gh_view 4 类 fallback 行为
"""
import sys
from pathlib import Path
from unittest.mock import patch, MagicMock

sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))
import bookmark_sop

def test_gh_success():
    """成功路径：返回 (stars, desc)"""
    with patch('subprocess.run') as mock_run:
        mock_run.side_effect = [
            MagicMock(returncode=0, stdout='/usr/bin/gh'),  # which gh
            MagicMock(returncode=0, stdout='{"stargazerCount": 84508, "description": "TradingAgents"}'),
        ]
        stars, desc = bookmark_sop.gh_view('tauricresearch/tradingagents')
        assert stars == 84508
        assert desc == 'TradingAgents'
    print("  ✅ gh 成功：返回 (84508, 'TradingAgents')")

def test_gh_not_installed():
    """gh 未装：返回 (None, None)"""
    with patch('subprocess.run') as mock_run:
        mock_run.return_value = MagicMock(returncode=1, stdout='')  # which gh 失败
        stars, desc = bookmark_sop.gh_view('x/y')
        assert stars is None and desc is None
    print("  ✅ gh 未装：返回 (None, None)")

def test_gh_repo_404():
    """仓库 404：返回 (None, None)"""
    with patch('subprocess.run') as mock_run:
        mock_run.side_effect = [
            MagicMock(returncode=0, stdout='/usr/bin/gh'),  # which gh
            MagicMock(returncode=1, stderr='Could not resolve to a Repository'),
        ]
        stars, desc = bookmark_sop.gh_view('nonexistent/repo')
        assert stars is None and desc is None
    print("  ✅ 仓库 404：返回 (None, None)")

def test_gh_timeout():
    """超时：返回 (None, None)"""
    import subprocess
    with patch('subprocess.run') as mock_run:
        mock_run.side_effect = [
            MagicMock(returncode=0, stdout='/usr/bin/gh'),  # which gh
            subprocess.TimeoutExpired(cmd='gh', timeout=15),
        ]
        stars, desc = bookmark_sop.gh_view('slow/repo')
        assert stars is None and desc is None
    print("  ✅ gh 超时：返回 (None, None)")

def test_gh_real_call():
    """真实 gh 调用（跳过若 gh 未认证）"""
    import subprocess
    r = subprocess.run(['gh', 'auth', 'status'], capture_output=True, text=True, timeout=5)
    if r.returncode != 0:
        print("  ⏭️  跳过：gh 未认证")
        return
    stars, desc = bookmark_sop.gh_view('virattt/ai-hedge-fund', timeout=10)
    assert stars is not None and stars > 50000, f"expected >50k, got {stars}"
    print(f"  ✅ 真实 gh 调用：virattt/ai-hedge-fund → {stars} stars, '{desc[:30]}'")

if __name__ == '__main__':
    print("=== test_gh_view.py ===")
    test_gh_success()
    test_gh_not_installed()
    test_gh_repo_404()
    test_gh_timeout()
    test_gh_real_call()
    print("\n✅ 全部通过")
