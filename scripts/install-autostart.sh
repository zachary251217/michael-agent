#!/bin/sh
# 讓 Michael 登入 Mac 後自動在背景執行（macOS）。
#   1. Hermes gateway（Telegram、網頁用的本機 API）：使用 Hermes 官方的 `hermes gateway install`
#   2. Michael 網頁伺服器（http://127.0.0.1:8700）：安裝 LaunchAgent，當掉會自動重開
# 用法：./scripts/install-autostart.sh            安裝或重新安裝
#       ./scripts/install-autostart.sh --uninstall  移除兩個背景服務
# 注意：專案不可放在「文件／桌面／下載」，macOS 會擋背景服務讀取這些資料夾。
set -e
ROOT=$(cd "$(dirname "$0")/.." && pwd)
LABEL=local.michael.web
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
LOG="$HOME/Library/Logs/michael-web.log"
DOMAIN="gui/$(id -u)"

if [ "$1" = "--uninstall" ]; then
  launchctl bootout "$DOMAIN/$LABEL" 2>/dev/null || true
  rm -f "$PLIST"
  hermes gateway uninstall || true
  echo "已移除自動啟動。"
  exit 0
fi

case "$ROOT" in
  "$HOME/Documents"*|"$HOME/Desktop"*|"$HOME/Downloads"*)
    echo "專案在 $ROOT，macOS 會擋背景服務讀取這裡；請先把專案搬到例如 ~/michael-agent"; exit 1;;
esac

echo "== 1/2 Hermes gateway 背景服務"
hermes gateway install --start-now --start-on-login

echo "== 2/2 Michael 網頁伺服器 LaunchAgent"
mkdir -p "$HOME/Library/LaunchAgents" "$HOME/Library/Logs"
cat > "$PLIST" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key>
  <array><string>/bin/sh</string><string>$ROOT/web/start.sh</string></array>
  <key>WorkingDirectory</key><string>$ROOT</string>
  <key>EnvironmentVariables</key>
  <dict><key>PATH</key><string>$HOME/.local/bin:/usr/local/bin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin</string></dict>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><true/>
  <key>ThrottleInterval</key><integer>15</integer>
  <key>StandardOutPath</key><string>$LOG</string>
  <key>StandardErrorPath</key><string>$LOG</string>
</dict>
</plist>
EOF
launchctl bootout "$DOMAIN/$LABEL" 2>/dev/null || true
launchctl bootstrap "$DOMAIN" "$PLIST"
echo "完成。網頁：http://127.0.0.1:8700　網頁記錄：$LOG"
