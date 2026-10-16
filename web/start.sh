#!/bin/sh
# 啟動 Michael 網頁（http://127.0.0.1:8700）。需先執行 `hermes gateway run`。
# 使用 Hermes 自帶的 Python（內含 aiohttp、edge_tts、faster_whisper）。
cd "$(dirname "$0")/.." || exit 1
# 有多個 Hermes 環境時，挑裝有語音套件（edge_tts）的那一個
PY=""
for d in "$HOME"/.hermes/installs/*/environments/*/venv; do
  ls "$d"/lib/python*/site-packages/edge_tts >/dev/null 2>&1 && { PY="$d/bin/python"; break; }
done
[ -x "$PY" ] || { echo "找不到 Hermes 的 Python，請確認 Hermes 已安裝"; exit 1; }
exec "$PY" web/server.py
