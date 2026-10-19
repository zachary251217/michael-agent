#!/bin/sh
# 修復語音合成：Hermes 釘選的 edge-tts 7.2.7 會被微軟回 403，需升級到 7.3.1 以上。
# Hermes 更新或重建環境後會裝回舊版，屆時再執行一次這支即可（不需重開電腦）。
# 用法：./scripts/fix-voice.sh   （之後重新啟動 hermes gateway 與 ./web/start.sh）
UV=$(find "$HOME/.hermes/tools" -maxdepth 3 -name uv -type f 2>/dev/null | head -1)
[ -x "$UV" ] || { echo "找不到 Hermes 自帶的 uv"; exit 1; }
found=0
for d in "$HOME"/.hermes/installs/*/environments/*/venv; do
  ls "$d"/lib/python*/site-packages/edge_tts >/dev/null 2>&1 || continue
  found=1
  "$UV" pip install --quiet --python "$d/bin/python" "edge-tts==7.3.1" && echo "已升級：$d"
done
[ "$found" = 1 ] || echo "沒有找到安裝 edge-tts 的 Hermes 環境"
