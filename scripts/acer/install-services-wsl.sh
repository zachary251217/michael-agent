#!/usr/bin/env bash
# 在 Acer 的 WSL（Ubuntu，已開啟 systemd）執行：安裝 Michael 的常駐服務，取代 Mac 的 LaunchAgent。
#   1. Hermes gateway（Telegram、網頁用的 API、排程）：官方 `hermes gateway install`（systemd 使用者服務）
#   2. michael-web.service：網頁伺服器 http://127.0.0.1:8700（當掉自動重開）
#   3. michael-pricewatch.timer：每 5 分鐘檢查台股到價提醒（盤中才實際檢查）
#   4. michael-voice.service：專屬聲音（只有在 ~/michael-voice/qwen-cuda 環境存在時才裝，見 docs 第 7 步）
# Mac 上的「早上保持清醒」「盤中保持清醒」不需要：Acer 在 Windows 電源設定裡設成永不睡眠。
# 用法：bash install-services-wsl.sh             安裝或重新安裝
#       bash install-services-wsl.sh --uninstall 移除（gateway 用 hermes gateway uninstall）
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
UNITS="$HOME/.config/systemd/user"
PATH_LINE="Environment=PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin"

if [ "${1:-}" = "--uninstall" ]; then
  systemctl --user disable --now michael-web.service michael-pricewatch.timer michael-voice.service 2>/dev/null || true
  rm -f "$UNITS"/michael-web.service "$UNITS"/michael-pricewatch.{service,timer} "$UNITS"/michael-voice.service
  systemctl --user daemon-reload
  hermes gateway uninstall || true
  echo "已移除 Michael 的常駐服務。"; exit 0
fi

[ "$(ps -p 1 -o comm=)" = "systemd" ] || { echo "WSL 還沒開啟 systemd：在 /etc/wsl.conf 加上 [boot] systemd=true，然後在 Windows 執行 wsl --shutdown 再重開"; exit 1; }
mkdir -p "$UNITS"

echo "== 1/4 Hermes gateway"
hermes gateway install --start-now --start-on-login

echo "== 2/4 網頁伺服器"
cat > "$UNITS/michael-web.service" <<EOF
[Unit]
Description=Michael 網頁（http://127.0.0.1:8700）
After=network-online.target

[Service]
WorkingDirectory=$ROOT
ExecStart=/bin/sh $ROOT/web/start.sh
$PATH_LINE
Restart=always
RestartSec=15

[Install]
WantedBy=default.target
EOF

echo "== 3/4 台股到價提醒（每 5 分鐘）"
cat > "$UNITS/michael-pricewatch.service" <<EOF
[Unit]
Description=Michael 台股到價提醒檢查

[Service]
Type=oneshot
WorkingDirectory=$ROOT
ExecStart=/usr/bin/env python3 $ROOT/scripts/pricewatch.py check
$PATH_LINE
EOF
cat > "$UNITS/michael-pricewatch.timer" <<EOF
[Unit]
Description=每 5 分鐘檢查台股到價提醒

[Timer]
OnBootSec=2min
OnUnitActiveSec=5min

[Install]
WantedBy=timers.target
EOF

UNIT_LIST="michael-web.service michael-pricewatch.timer"
echo "== 4/4 專屬聲音"
if [ -x "$HOME/michael-voice/qwen-cuda/bin/python" ]; then
  cat > "$UNITS/michael-voice.service" <<EOF
[Unit]
Description=Michael 專屬聲音（Qwen3-TTS，127.0.0.1:8710）

[Service]
ExecStart=$HOME/michael-voice/qwen-cuda/bin/python $ROOT/scripts/voice/qwen_server_cuda.py
Environment=HF_HOME=$HOME/michael-voice/hf
Restart=always
RestartSec=30

[Install]
WantedBy=default.target
EOF
  UNIT_LIST="$UNIT_LIST michael-voice.service"
else
  echo "  還沒建立 ~/michael-voice/qwen-cuda，先略過（語音會自動用 Edge）。"
fi

systemctl --user daemon-reload
systemctl --user enable --now $UNIT_LIST
echo
echo "完成。讓服務在沒登入 WSL 時也持續執行（只需一次）：sudo loginctl enable-linger $USER"
echo "檢查：systemctl --user status michael-web.service；curl -s http://127.0.0.1:8700/api/health"
