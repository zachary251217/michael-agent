#!/bin/sh
# 安裝 Michael 專屬聲音服務：LaunchAgent local.michael.voice 常駐執行 scripts/voice/qwen_server.py（127.0.0.1:8710）。
# 需要先有 ~/michael-voice（Qwen 環境、模型、ref/ref-all.wav 與 ref-all.txt）。紀錄在 ~/Library/Logs/michael-voice.log。
# 用法：./scripts/install-voice.sh             安裝或重新安裝
#       ./scripts/install-voice.sh --uninstall 移除（網頁與 Telegram 會自動改用 Edge 語音）
set -e
LABEL=local.michael.voice
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
DOMAIN="gui/$(id -u)"
PY="$HOME/michael-voice/qwen/.venv/bin/python"
SERVER="$(cd "$(dirname "$0")" && pwd)/voice/qwen_server.py"

if [ "$1" = "--uninstall" ]; then
  launchctl bootout "$DOMAIN/$LABEL" 2>/dev/null || true
  rm -f "$PLIST"
  echo "已移除專屬聲音服務，語音會改用 Edge。"
  exit 0
fi

[ -x "$PY" ] || { echo "找不到 $PY，請先建立 ~/michael-voice 的 Qwen 環境"; exit 1; }
mkdir -p "$HOME/Library/LaunchAgents"
cat > "$PLIST" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key>
  <array><string>$PY</string><string>$SERVER</string></array>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><true/>
  <key>ThrottleInterval</key><integer>30</integer>
  <key>StandardOutPath</key><string>$HOME/Library/Logs/michael-voice.log</string>
  <key>StandardErrorPath</key><string>$HOME/Library/Logs/michael-voice.log</string>
</dict>
</plist>
EOF
launchctl bootout "$DOMAIN/$LABEL" 2>/dev/null || true
launchctl bootstrap "$DOMAIN" "$PLIST"
echo "完成：專屬聲音服務啟動中（約 10 秒載入模型），紀錄在 ~/Library/Logs/michael-voice.log"
