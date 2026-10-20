#!/usr/bin/env bash
# 在 Acer 的 WSL（Ubuntu）裡執行：從 Mac 打包的兩個檔案還原 Michael（步驟見 docs/acer-migration.md 第 4 步）。
# 事前：已安裝 Hermes（curl -fsSL https://hermes-agent.nousresearch.com/install.sh | bash）與系統套件。
#
# 用法：bash restore-on-acer.sh <michael-data-*.tar.gz> <michael-secrets-*.tar.gz>
# 做的事：
#   1. 驗證檔案完整（SHA-256）
#   2. 專案還原到 ~/michael-agent（從 git bundle clone，含全部提交紀錄）
#   3. web/data（自選股、到價提醒）
#   4. Hermes profile 用官方 `hermes profile import` 匯入成 michael
#   5. 放回憑證（.env、Google 授權檔，權限 600）
#   6. 把設定與排程裡 Mac 的路徑 /Users/apple/michael-agent 改成這台的 ~/michael-agent
#   7. 錄音放到 ~/michael-voice/ref
set -euo pipefail
DATA="${1:?用法：bash restore-on-acer.sh <michael-data-*.tar.gz> <michael-secrets-*.tar.gz>}"
SECRETS="${2:?缺少 michael-secrets-*.tar.gz}"
PROJECT="$HOME/michael-agent"
PROFILE="$HOME/.hermes/profiles/michael"

command -v hermes >/dev/null || { echo "找不到 hermes，請先安裝 Hermes 並重新開啟終端機"; exit 1; }
for cmd in git ffmpeg sqlite3 python3 curl; do
  command -v "$cmd" >/dev/null || { echo "缺少 $cmd，請先執行：sudo apt install -y git ffmpeg sqlite3 python3 curl"; exit 1; }
done
[ -e "$PROJECT" ] && { echo "$PROJECT 已存在，為了不覆蓋現有內容先停止。要重來請先改名或刪除它。"; exit 1; }
[ -e "$PROFILE" ] && { echo "$PROFILE 已存在（已經有 michael profile），先停止。"; exit 1; }

WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT

echo "== 1/7 驗證檔案"
tar -xzf "$DATA" -C "$WORK"
(cd "$WORK" && sha256sum -c SHA256SUMS)

echo "== 2/7 專案 → $PROJECT"
git clone -q "$WORK/michael-agent.bundle" "$PROJECT"
git -C "$PROJECT" remote remove origin   # bundle 只是搬家用，之後不需要這個來源
git -C "$PROJECT" log --oneline -1

echo "== 3/7 網頁資料"
tar -xzf "$WORK/web-data.tar.gz" -C "$PROJECT/web"

echo "== 4/7 Hermes profile"
hermes profile import "$WORK/michael-profile.tar.gz" --name michael

echo "== 5/7 憑證"
tar -xzf "$SECRETS" -C "$PROFILE"
chmod 600 "$PROFILE/.env" "$PROFILE"/google_*.json 2>/dev/null || chmod 600 "$PROFILE/.env"

echo "== 6/7 路徑改成這台電腦"
for f in "$PROFILE/config.yaml" "$PROFILE/cron/jobs.json"; do
  [ -f "$f" ] && sed -i "s#/Users/apple/michael-agent#$PROJECT#g" "$f" && echo "  已更新 $f"
done
grep -rl "/Users/apple" "$PROFILE/config.yaml" "$PROFILE/cron/jobs.json" 2>/dev/null && echo "  ⚠ 還有 Mac 路徑，請檢查上面列出的檔案" || true

echo "== 7/7 錄音"
mkdir -p "$HOME/michael-voice"
tar -xzf "$WORK/voice-ref.tar.gz" -C "$HOME/michael-voice"
chmod 700 "$HOME/michael-voice/ref"

echo
echo "還原完成。接下來（docs/acer-migration.md 第 5 步起）："
echo "  1. 重新登入 Codex：hermes -p michael model（選 OpenAI Codex，照畫面登入）"
echo "  2. 刪掉傳過來的兩個壓縮檔（Windows 的「下載」資料夾），憑證已經放好了"
echo "  3. 安裝常駐服務：bash $PROJECT/scripts/acer/install-services-wsl.sh"
