# Typora 集成前置条件

`bookmark_sop.py` 的 `--open` 参数依赖一个外部脚本 `~/.hermes/scripts/open_typora.sh`。
本文件说明为什么需要这个脚本 + 如何创建。

## 为什么需要脚本

直接 `exec /mnt/d/Softwares/Typora/Typora.exe` 在 WSL 内会被立即 detach（静默退出）。
解决：经 PowerShell `Start-Process` spawn，与 WSL 进程解耦。

## 脚本内容

创建 `~/.hermes/scripts/open_typora.sh`：

```bash
#!/bin/bash
# open_typora.sh - WSL 内用 PowerShell 启动 Windows Typora
# 用法: bash ~/.hermes/scripts/open_typora.sh <WSL文件路径>
set -e
INPUT="$1"
if [ -z "$INPUT" ]; then echo "用法: $0 <WSL文件路径>"; exit 1; fi
if [ ! -f "$INPUT" ]; then echo "❌ 文件不存在: $INPUT"; exit 1; fi

WIN_PATH=$(wslpath -w "$INPUT")
ORIG_CWD=$(pwd)
cd /tmp 2>/dev/null || cd /  # 关键：跳出 UNC cwd

'/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe' -NoProfile -Command \
    "Start-Process '<Typora install path>\Typora.exe' -ArgumentList '$WIN_PATH'" \
  2>&1 | head -20

sleep 3
TYPORA_PID=$(/mnt/c/Windows/System32/tasklist.exe 2>/dev/null | grep -i "Typora.exe" | head -1 | awk '{print $2}')
if [ -n "$TYPORA_PID" ]; then
  echo "✅ Typora 已启动 (PID: $TYPORA_PID)"
else
  echo "⚠️  未检测到 Typora 进程，启动可能失败"
fi

cd "$ORIG_CWD" 2>/dev/null || true
```

## 步骤

```bash
mkdir -p ~/.hermes/scripts
# 把上面内容粘到 ~/.hermes/scripts/open_typora.sh
chmod +x ~/.hermes/scripts/open_typora.sh

# 测试
bash ~/.hermes/scripts/open_typora.sh /etc/hostname
# 期望：✅ Typora 已启动 (PID: xxxxx)
```

## macOS 适配

如果用 macOS（不是 WSL），把脚本内的 PowerShell 替换为 `open`：

```bash
#!/bin/bash
INPUT="$1"
WIN_PATH=$(echo "$INPUT" | sed 's|/mnt/c/|/Users/|; s|^/c/|/Users/|')
open -a "Typora" "$WIN_PATH"
```

## 失败降级

`bookmark_sop.py --open` 调脚本失败时：
- 脚本不存在 → 打印提示，不报错（pipeline 仍成功）
- Typora 启动失败 → 打印提示，不报错
- 路径错误 → 脚本内 check 抛错

## 跨平台支持

`bookmark_sop.py` 检测到 `open_typora.sh` 缺失时不会中断，但会提示用户创建。
