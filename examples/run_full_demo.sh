#!/bin/bash
# run_full_demo.sh - 4 大扩展全开演示
# 用法：bash examples/run_full_demo.sh
set -e

PROJ="$(cd "$(dirname "$0")/.." && pwd)"
cd "$PROJ"

echo "============================================"
echo "  Bookmark Rename v2.0 完整功能演示"
echo "============================================"
echo

echo "[1/4] 基础模式：合并 2 个源 + 拉真实 Stars"
python3 src/bookmark_sop.py \
  examples/input/sample1_github.html \
  examples/input/sample2_default.html \
  -o examples/output/demo1_basic.html \
  --root "💰 My Bookmarks" \
  --group-config examples/input/groups.json

echo
echo "[2/4] LLM 模式：调 DeepSeek 生成中文"
python3 src/bookmark_sop.py \
  examples/input/sample1_github.html \
  -o examples/output/demo2_llm.html \
  --root "💰 LLM Demo" \
  --llm

echo
echo "[3/4] 类型过滤：自动 3 分组（github/web/video）"
python3 src/bookmark_sop.py \
  examples/input/mixed.html \
  -o examples/output/demo3_typed.html \
  --root "💰 Type Demo" \
  --type all \
  --skip-gh

echo
echo "[4/4] 全开模式：LLM + 自动 Typora + 真实 Stars"
python3 src/bookmark_sop.py \
  examples/input/sample1_github.html \
  examples/input/sample2_default.html \
  examples/input/mixed.html \
  -o examples/output/demo4_full.html \
  --root "💰 Full Demo" \
  --group-config examples/input/groups.json \
  --llm --open

echo
echo "============================================"
echo "  ✅ 4 个演示完成，产物在 examples/output/"
echo "============================================"
ls -la examples/output/
