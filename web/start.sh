#!/bin/sh
# 啟動 Michael 網頁（http://127.0.0.1:8700）。Hermes gateway 需同時在執行。
# 使用 Hermes 自帶的 Python（內含 aiohttp、edge_tts、faster_whisper）。
# 開機自動啟動由 scripts/install-autostart.sh 安裝的 LaunchAgent 呼叫這支。
cd "$(dirname "$0")/.." || exit 1
# Hermes 更新時會建立新環境；挑最新、且裝有語音套件（edge_tts）的那一個
PY=""
for d in $(ls -td "$HOME"/.hermes/installs/*/environments/*/venv 2>/dev/null); do
  ls "$d"/lib/python*/site-packages/edge_tts >/dev/null 2>&1 && { PY="$d/bin/python"; break; }
done
[ -x "$PY" ] || { echo "找不到 Hermes 的 Python，請確認 Hermes 已安裝"; exit 1; }
# edge-tts 7.2.7 會被微軟拒絕（403），語音回覆會失敗；Hermes 重建環境後會裝回舊版，這裡自動修復
if ! "$PY" -c "import edge_tts, sys; v = tuple(int(x) for x in edge_tts.__version__.split('.')[:2]); sys.exit(0 if v >= (7, 3) else 1)" 2>/dev/null; then
  echo "語音套件版本過舊，自動執行 scripts/fix-voice.sh"
  ./scripts/fix-voice.sh
fi
echo "啟動：$(date '+%Y-%m-%d %H:%M:%S')  Python：$PY"
exec "$PY" web/server.py
