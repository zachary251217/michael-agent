#!/bin/sh
# 啟動 Michael 網頁（http://127.0.0.1:8700）。Hermes gateway 需同時在執行。
# 使用 Hermes 自帶、含 aiohttp 的 Python；語音套件可稍後安裝。
# 開機自動啟動由 scripts/install-autostart.sh 安裝的 LaunchAgent 呼叫這支。
cd "$(dirname "$0")/.." || exit 1
# Hermes 更新時會建立新環境；挑最新、且可執行網頁的那一個
PY=""
for d in $(ls -td "$HOME"/.hermes/installs/*/environments/*/venv 2>/dev/null); do
  ls "$d"/lib/python*/site-packages/aiohttp >/dev/null 2>&1 && { PY="$d/bin/python"; break; }
done
[ -x "$PY" ] || { echo "找不到 Hermes 的 Python，請確認 Hermes 已安裝"; exit 1; }
# 只有已有 edge-tts 時才檢查版本；文字版不需要語音套件。
if "$PY" -c "import edge_tts" 2>/dev/null && ! "$PY" -c "import edge_tts, sys; v = tuple(int(x) for x in edge_tts.__version__.split('.')[:2]); sys.exit(0 if v >= (7, 3) else 1)" 2>/dev/null; then
  echo "語音套件版本過舊，自動執行 scripts/fix-voice.sh"
  ./scripts/fix-voice.sh
fi
echo "啟動：$(date '+%Y-%m-%d %H:%M:%S')  Python：$PY"
exec "$PY" web/server.py
