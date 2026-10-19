#!/bin/sh
# 讓早上的提醒準時送出：平日 06:50 起讓 Mac 保持清醒到 08:40（07:00 叫起床、08:30 盤前早報），
# 08:25 起由 local.michael.marketawake（scripts/install-pricewatch.sh）接手到收盤。
# 這只是使用者層級的背景服務，不改系統設定。Mac 要在 06:50 前醒來，另需使用者自己執行一次：
#     sudo pmset repeat wakeorpoweron MTWRF 06:48:00
# （取消排程喚醒：sudo pmset repeat cancel）
# 用法：./scripts/install-morning-wake.sh             安裝或重新安裝
#       ./scripts/install-morning-wake.sh --uninstall 移除
set -e
LABEL=local.michael.morningwake
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
DOMAIN="gui/$(id -u)"

if [ "$1" = "--uninstall" ]; then
  launchctl bootout "$DOMAIN/$LABEL" 2>/dev/null || true
  rm -f "$PLIST"
  echo "已移除早晨保持清醒服務。"
  exit 0
fi

mkdir -p "$HOME/Library/LaunchAgents"
cat > "$PLIST" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key>
  <array><string>/usr/bin/caffeinate</string><string>-i</string><string>-t</string><string>6600</string></array>
  <key>StartCalendarInterval</key>
  <array>
$(for d in 1 2 3 4 5; do echo "    <dict><key>Weekday</key><integer>$d</integer><key>Hour</key><integer>6</integer><key>Minute</key><integer>50</integer></dict>"; done)
  </array>
</dict>
</plist>
EOF
launchctl bootout "$DOMAIN/$LABEL" 2>/dev/null || true
launchctl bootstrap "$DOMAIN" "$PLIST"
echo "完成：平日 06:50 起保持清醒到 08:40。記得另外執行一次排程喚醒："
echo "    sudo pmset repeat wakeorpoweron MTWRF 06:48:00"
