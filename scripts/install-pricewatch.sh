#!/bin/sh
# 安裝台股到價提醒的背景檢查（LaunchAgent local.michael.pricewatch，每 5 分鐘執行一次 pricewatch.py check；
# 程式自己判斷是否為交易日盤中 09:00–13:35，其餘時間直接略過）。不用模型額度。
# 同時安裝 local.michael.marketawake：平日 08:25 起讓 Mac 保持清醒到 13:45（caffeinate -i，只防閒置睡眠；
# 闔上筆電仍會睡），讓 08:29 盤前早報與盤中檢查能準時執行。
# 用法：./scripts/install-pricewatch.sh            安裝或重新安裝
#       ./scripts/install-pricewatch.sh --uninstall  移除
set -e
ROOT=$(cd "$(dirname "$0")/.." && pwd)
LABEL=local.michael.pricewatch
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
LOG="$HOME/Library/Logs/michael-pricewatch.log"
DOMAIN="gui/$(id -u)"

if [ "$1" = "--uninstall" ]; then
  launchctl bootout "$DOMAIN/$LABEL" 2>/dev/null || true
  launchctl bootout "$DOMAIN/local.michael.marketawake" 2>/dev/null || true
  rm -f "$PLIST" "$HOME/Library/LaunchAgents/local.michael.marketawake.plist"
  echo "已移除到價提醒背景檢查與盤中保持清醒。"
  exit 0
fi

mkdir -p "$HOME/Library/LaunchAgents" "$HOME/Library/Logs"
cat > "$PLIST" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key>
  <array><string>/usr/bin/python3</string><string>$ROOT/scripts/pricewatch.py</string><string>check</string></array>
  <key>WorkingDirectory</key><string>$ROOT</string>
  <key>EnvironmentVariables</key>
  <dict><key>PATH</key><string>$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin</string></dict>
  <key>StartInterval</key><integer>300</integer>
  <key>RunAtLoad</key><true/>
  <key>StandardOutPath</key><string>$LOG</string>
  <key>StandardErrorPath</key><string>$LOG</string>
</dict>
</plist>
EOF
launchctl bootout "$DOMAIN/$LABEL" 2>/dev/null || true
launchctl bootstrap "$DOMAIN" "$PLIST"
AWAKE="$HOME/Library/LaunchAgents/local.michael.marketawake.plist"
{
  cat <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>local.michael.marketawake</string>
  <key>ProgramArguments</key><array><string>/usr/bin/caffeinate</string><string>-i</string><string>-t</string><string>19200</string></array>
  <key>StartCalendarInterval</key>
  <array>
EOF
  for d in 1 2 3 4 5; do echo "    <dict><key>Weekday</key><integer>$d</integer><key>Hour</key><integer>8</integer><key>Minute</key><integer>25</integer></dict>"; done
  cat <<EOF
  </array>
</dict>
</plist>
EOF
} > "$AWAKE"
launchctl bootout "$DOMAIN/local.michael.marketawake" 2>/dev/null || true
launchctl bootstrap "$DOMAIN" "$AWAKE"
echo "完成。每 5 分鐘檢查一次（只在交易日盤中實際檢查）；平日 08:25–13:45 保持清醒。記錄：$LOG"
