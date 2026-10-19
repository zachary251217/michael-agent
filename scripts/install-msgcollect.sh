#!/bin/sh
# 安裝 Michael 的訊息收集器：編譯 scripts/msgreader/main.swift → ~/michael-data/bin/michael-msgreader，
# 並建立 LaunchAgent local.michael.msgcollect，每 2 分鐘把新訊息收進 ~/michael-data/messages.sqlite（只讀來源、不回覆）。
# 收集器需要「完整磁碟取用權限」才讀得到「訊息」App 與通知中心，這項系統設定要使用者自己開：
#   系統設定 → 隱私權與安全性 → 完整磁碟取用權限 → ＋ → 按 ⌘⇧G 輸入 ~/michael-data/bin → 選 michael-msgreader
# 注意：每次重新編譯，程式簽章會改變，需要把舊的項目移除後重新加入。
# 用法：./scripts/install-msgcollect.sh             編譯並安裝
#       ./scripts/install-msgcollect.sh --uninstall 移除排程（保留已收集的資料）
set -e
LABEL=local.michael.msgcollect
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
DOMAIN="gui/$(id -u)"
BIN="$HOME/michael-data/bin/michael-msgreader"

if [ "$1" = "--uninstall" ]; then
  launchctl bootout "$DOMAIN/$LABEL" 2>/dev/null || true
  rm -f "$PLIST"
  echo "已移除訊息收集排程；資料仍在 ~/michael-data/messages.sqlite。"
  exit 0
fi

mkdir -p "$HOME/michael-data/bin" "$HOME/Library/LaunchAgents"
chmod 700 "$HOME/michael-data"
swiftc -O "$(dirname "$0")/msgreader/main.swift" -o "$BIN" 2>&1 | grep -v -i "deprecated\|NSUnarchiver\|^ *[0-9]* |\|^ *|" || true
cat > "$PLIST" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key>
  <array><string>$BIN</string><string>collect</string></array>
  <key>StartInterval</key><integer>120</integer>
  <key>RunAtLoad</key><true/>
  <key>StandardOutPath</key><string>$HOME/Library/Logs/michael-msgcollect.log</string>
  <key>StandardErrorPath</key><string>$HOME/Library/Logs/michael-msgcollect.log</string>
</dict>
</plist>
EOF
launchctl bootout "$DOMAIN/$LABEL" 2>/dev/null || true
launchctl bootstrap "$DOMAIN" "$PLIST"
echo "完成：每 2 分鐘收集一次，紀錄在 ~/Library/Logs/michael-msgcollect.log"
echo "還沒開權限的話：系統設定 → 隱私權與安全性 → 完整磁碟取用權限 → ＋ → $BIN"
