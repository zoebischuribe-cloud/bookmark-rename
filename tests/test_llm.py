"""test_llm.py - LLM 中文描述生成测试
测试：4 类 fallback + 描述清理 + 截断
"""
import sys, os
from pathlib import Path
from unittest.mock import patch, MagicMock

sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))
import bookmark_sop

def test_fallback_truncate():
    """降级：英文截 20 字"""
    cn = bookmark_sop.gen_cn_desc_from_en('TradingAgents: Multi-Agents LLM Financial Trading Framework')
    assert len(cn) <= 20
    print(f"  ✅ 降级：'{cn[:30]}...' (≤20 字)")

def test_fallback_empty():
    cn = bookmark_sop.gen_cn_desc_from_en('')
    assert cn == '无描述'
    print(f"  ✅ 空描述 → '无描述'")

def test_llm_with_mock():
    """mock LLM 响应：清理标点 + 截断"""
    fake_response = {
        'content': [{'text': '构建多代理金融交易框架。'}]
    }
    with patch('urllib.request.urlopen') as mock_urlopen, \
         patch('urllib.request.Request'):
        mock_urlopen.return_value.__enter__.return_value.read.return_value = \
            str(fake_response).replace("'", '"').encode('utf-8')
        cn = bookmark_sop.gen_cn_desc_with_llm(
            'tauricresearch/tradingagents',
            'TradingAgents: Multi-Agents LLM Financial Trading Framework'
        )
        # 应该清掉句号
        assert '。' not in cn
        assert len(cn) <= 20
    print(f"  ✅ LLM mock：清理标点 + 截断 → '{cn}'")

def test_llm_real():
    """真实 LLM 调用（需要 DEEPSEEK_API_KEY 或 hardcoded fallback）"""
    cn = bookmark_sop.gen_cn_desc_with_llm(
        'virattt/ai-hedge-fund',
        'An AI Hedge Fund Team'
    )
    assert len(cn) > 0
    assert len(cn) <= 20
    print(f"  ✅ 真实 LLM：virattt/ai-hedge-fund → '{cn}'")

if __name__ == '__main__':
    print("=== test_llm.py ===")
    test_fallback_truncate()
    test_fallback_empty()
    test_llm_with_mock()
    test_llm_real()
    print("\n✅ 全部通过")
