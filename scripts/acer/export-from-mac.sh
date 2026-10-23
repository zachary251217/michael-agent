#!/bin/sh
# 在 Mac 上執行：把 Michael 打包成兩個檔案，準備用 Tailscale 傳到 Acer（步驟見 docs/acer-migration.md）。
#
# 用法：./scripts/acer/export-from-mac.sh           試打包（Mac 照常運作，可以先確認檔案）
#       ./scripts/acer/export-from-mac.sh --stop    正式搬家：先停掉 Mac 上所有 Michael 服務再打包，
#                                                   避免兩台同時回 Telegram、同時推送排程，對話紀錄也最完整
#
# 產出在 ~/michael-transfer/（儲存庫外）：
#   michael-data-<時間>.tar.gz     專案（git bundle）、Hermes profile（官方 export：個性、設定、記憶、
#                                  對話紀錄、排程、技能；不含任何憑證）、web/data（自選股、到價提醒）、錄音
#   michael-secrets-<時間>.tar.gz  .env（Telegram、Notion、API 金鑰）與 Google 授權檔。只用 Tailscale 傳，
#                                  Acer 還原後兩邊都要刪掉。Codex 登入不打包，要在 Acer 重新登入。
set -e
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
PROFILE="$HOME/.hermes/profiles/michael"
OUT="$HOME/michael-transfer"
STAMP=$(date +%Y%m%d-%H%M)
WORK="$OUT/work-$STAMP"
SEC="$OUT/secrets-$STAMP"
DOMAIN="gui/$(id -u)"

if [ -n "$(git -C "$ROOT" status --porcelain)" ]; then
  echo "專案有尚未提交的變更，請先提交再打包（git bundle 只會帶走已提交的內容）。"; exit 1
fi

if [ "$1" = "--stop" ]; then
  echo "== 停止 Mac 上的 Michael 服務"
  hermes gateway stop || true
  for label in local.michael.web local.michael.pricewatch local.michael.marketawake local.michael.morningwake local.michael.voice; do
    launchctl bootout "$DOMAIN/$label" 2>/dev/null && echo "  已停止 $label" || true
  done
  echo "  （要在 Mac 恢復：hermes gateway start，以及重新執行各 scripts/install-*.sh）"
fi

mkdir -p "$WORK" "$SEC"
chmod 700 "$OUT" "$SEC"

echo "== 1/4 專案（git bundle，含所有提交紀錄）"
git -C "$ROOT" bundle create "$WORK/michael-agent.bundle" --all

echo "== 2/4 Hermes profile（官方匯出，不含憑證）"
hermes profile export michael -o "$WORK/michael-profile.tar.gz"

echo "== 3/4 網頁資料與錄音"
tar -czf "$WORK/web-data.tar.gz" --exclude 'data/news-cache' --exclude 'data/usq-cache' -C "$ROOT/web" data
tar -czf "$WORK/voice-ref.tar.gz" -C "$HOME/michael-voice" ref
(cd "$WORK" && shasum -a 256 michael-agent.bundle michael-profile.tar.gz web-data.tar.gz voice-ref.tar.gz > SHA256SUMS)
tar -czf "$OUT/michael-data-$STAMP.tar.gz" -C "$WORK" .

echo "== 4/4 憑證（另外一個檔案）"
cp -p "$PROFILE/.env" "$SEC/"
for f in google_token.json google_client_secret.json; do
  [ -f "$PROFILE/$f" ] && cp -p "$PROFILE/$f" "$SEC/"
done
tar -czf "$OUT/michael-secrets-$STAMP.tar.gz" -C "$SEC" .
chmod 600 "$OUT/michael-secrets-$STAMP.tar.gz" "$OUT/michael-data-$STAMP.tar.gz"
rm -rf "$WORK" "$SEC"
cp "$ROOT/scripts/acer/restore-on-acer.sh" "$OUT/restore-on-acer.sh"   # Acer 先用這支還原，專案解開前就能執行

echo
echo "完成："
ls -lh "$OUT/michael-data-$STAMP.tar.gz" "$OUT/michael-secrets-$STAMP.tar.gz" | awk '{print "  " $5 "  " $9}'
echo
# Mac 的 Tailscale App 在沙盒裡讀不到檔案路徑，所以用標準輸入（-）＋ --name 傳送
TS=/Applications/Tailscale.app/Contents/MacOS/Tailscale
ACER=$("$TS" status 2>/dev/null | awk '$4=="windows"{print $2; exit}')
echo "傳到 Acer（Acer 要先登入同一個 Tailscale 帳號）：複製下面整行到終端機執行"
echo "  for f in michael-data-$STAMP.tar.gz michael-secrets-$STAMP.tar.gz restore-on-acer.sh; do $TS file cp --update-interval=0 --name=\"\$f\" - ${ACER:-<Acer名稱>}: < \"$OUT/\$f\" && echo \"\$f 已送出\"; done"
