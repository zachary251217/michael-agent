# Michael 搬到 Acer（WSL2）步驟

使用者 2026-10-21 的決定：Acer 用 **WSL2（Windows 裡的 Ubuntu）**、檔案用 **Tailscale 直接傳**、對話紀錄與記憶**全部搬**。2026-10-23 補充：**音檔先不搬**，第 7 步延後。

搬完後 Michael 改由 Acer 24 小時執行；Mac 上的 Michael 停掉，Mac 和 iPhone 都改連 Acer。

2026-10-24 收尾：Mac 的 `michael` Hermes profile 已用 `hermes -p michael gateway stop` 停駐，五個 `local.michael.*` LaunchAgent 已停用並卸載；共享的 `ai.hermes.gateway` 保留給其他 profile。Acer 健康端點經 Mac Tailscale 查詢正常。不要只用 `launchctl bootout` 當作永久停用：原服務設有登入自啟。若日後回切 Mac，先停 Acer 的 Michael，再解除 Mac profile 停駐和逐項恢復服務，避免兩台同時輪詢同一 Telegram bot 或重複跑排程。

| 會搬過去 | 不會搬（要在 Acer 重做） |
|---|---|
| 專案（含全部提交紀錄）、個性 SOUL.md、設定、記憶、Telegram／網頁對話紀錄、提醒排程、技能、自選股與到價提醒 | 音檔（使用者決定稍後再搬）、Codex 登入（已在 Acer 重新登入）、Mac 專用的保持清醒與早上喚醒、手機訊息收集（只能在 Mac） |

`.env`（Telegram、Notion、API 金鑰）與 Google 授權檔會單獨打成一個「憑證包」，只用 Tailscale 傳，還原後兩台都要刪掉。

---

## 1. Acer：Windows 端準備（約 15 分鐘）

1. **Windows 更新**到最新，**NVIDIA 驅動**也更新到最新（WSL 裡用顯卡靠的是 Windows 的驅動）。
2. **記下顯卡型號與專用記憶體**：工作管理員 → 效能 → GPU（例如「GTX 1650，4 GB」），第 7 步要用。
3. **電源**：設定 → 系統 → 電源 → 接上電源時「永不」睡眠；控制台 → 電源選項 → 「選擇蓋上螢幕時的行為」→ 接上電源時「不做任何事」。
4. **安裝 Tailscale**（官網下載 Windows 版），用跟 Mac、iPhone **同一個帳號**登入。

## 2. 安裝 WSL2（約 10 分鐘）

1. 用「系統管理員」開 PowerShell：
   ```powershell
   wsl --install -d Ubuntu-24.04
   ```
   完成後重開機，Ubuntu 會要你設定使用者名稱與密碼（自己記好）。
2. 在 Ubuntu 裡開啟 systemd（常駐服務需要）：
   ```bash
   printf '[boot]\nsystemd=true\n' | sudo tee /etc/wsl.conf
   ```
3. 在 Windows 的使用者資料夾（`C:\Users\你的名稱\`）建立 `.wslconfig`，內容：
   ```ini
   [wsl2]
   memory=16GB
   vmIdleTimeout=-1

   [general]
   instanceIdleTimeout=-1
   ```
   `memory` 讓 WSL 最多用 16 GB（Acer 共 24 GB）。`instanceIdleTimeout=-1` 防止 Ubuntu 發行版閒置關閉；`vmIdleTimeout=-1` 防止其虛擬機閒置關閉。Microsoft 說明 systemd 服務本身不會讓 WSL 保持運行，設定後仍要實測。
4. 在 PowerShell 執行 `wsl --shutdown`，再重新打開 Ubuntu。

## 3. WSL 裡安裝 Hermes 與工具（約 10 分鐘）

```bash
sudo apt update && sudo apt install -y git curl ffmpeg sqlite3 python3 python3-venv
curl -fsSL https://hermes-agent.nousresearch.com/install.sh | bash
source ~/.bashrc
```

裝完先**不要**在 Acer 設定 Telegram，第 5 步會用搬過去的設定。

## 4. 在 Mac 打包、傳到 Acer、還原（正式切換，約 15 分鐘）

> 2026-10-23 本次已使用 `michael-data-20261023-1821-no-audio.tar.gz`、`michael-secrets-20261023-1821-for-no-audio.tar.gz` 和 `restore-on-acer-no-audio.sh` 完成還原。下列舊版通用指令仍會包含聲音錄音，**本次不要重跑**。日後若要重新打包，先更新匯出腳本並重新核對排除音檔的清單。

> 從這一步開始 Mac 上的 Michael 會停止；做完第 5 步前，Telegram 與網頁會暫停一下。

**在 Mac（專案資料夾）**：

```bash
./scripts/acer/export-from-mac.sh --stop
```

它會先停掉 Mac 上的 Michael，再在 `~/michael-transfer/` 產生三個檔案，最後印出傳檔指令，照著執行：
- `michael-data-*.tar.gz`
- `michael-secrets-*.tar.gz`
- `restore-on-acer.sh`

匯出腳本最後會印出已填好 Acer 名稱的傳送指令，直接複製執行即可。它長這樣（`laptop-cg5kfebn` 是 Acer 在 Tailscale 上的名稱，`tailscale status` 中系統為 windows 的那一台）：

```bash
cd ~/michael-transfer && for f in michael-data-*.tar.gz michael-secrets-*.tar.gz restore-on-acer.sh; do /Applications/Tailscale.app/Contents/MacOS/Tailscale file cp --update-interval=0 --name="$f" - laptop-cg5kfebn: < "$f" && echo "$f 已送出"; done
```

為什麼不直接寫檔名：Mac 的 Tailscale App 在 macOS 沙盒裡執行，`file cp <檔案路徑>` 會失敗並顯示「runs in a macOS sandbox that can't read files」，所以改由標準輸入（`-`）＋ `--name` 傳送。Acer 的 Windows 會把檔案放到「下載」資料夾。

**在 Acer 的 Ubuntu**（把 `你的名稱` 換成 Windows 使用者名稱）：

```bash
cp /mnt/c/Users/你的名稱/Downloads/{michael-data-*.tar.gz,michael-secrets-*.tar.gz,restore-on-acer.sh} ~/
bash ~/restore-on-acer.sh ~/michael-data-*.tar.gz ~/michael-secrets-*.tar.gz
```

還原腳本會檢查檔案完整、把專案放到 `~/michael-agent`，並用官方 `hermes profile import` 匯入 michael、放回憑證，再把設定與排程裡的 Mac 路徑改成 Acer 的。

## 5. 重新登入 Codex、開啟常駐服務

```bash
hermes -p michael model          # 選 OpenAI Codex，照畫面登入（網址貼到 Windows 的瀏覽器）
bash ~/michael-agent/scripts/acer/install-services-wsl.sh
sudo loginctl enable-linger $USER
```

`install-services-wsl.sh` 會裝好：
- Hermes gateway：Telegram、排程。
- 網頁伺服器：127.0.0.1:8700。
- 台股到價提醒：每 5 分鐘檢查一次。
- 專屬聲音：裝好第 7 步才會有。

**刪掉憑證包**：Windows「下載」裡和 `~/` 的 `michael-secrets-*.tar.gz` 都刪掉；Mac 的 `~/michael-transfer/` 也整個刪掉。2026-10-23 已刪除 Acer「下載」中的資料與憑證壓縮檔，以及 Mac 遷移憑證壓縮檔；Mac 其他移交檔仍保留待整理。

**讓 Acer 開機登入後自動啟動 WSL**（Windows PowerShell，一次就好）。此排程只在登入後執行；重開機若停在 Windows 登入畫面，不能算已恢復 24/7：

```powershell
$a = New-ScheduledTaskAction -Execute "wsl.exe" -Argument "-d Ubuntu-24.04 --exec /bin/true"
$t = New-ScheduledTaskTrigger -AtLogOn
Register-ScheduledTask -TaskName "Michael WSL" -Action $a -Trigger $t
```

## 6. 網址改到 Acer

1. **Acer（Windows PowerShell）**：
   ```powershell
   tailscale serve --bg --https=443 http://127.0.0.1:8700
   ```
   畫面會顯示新網址，例如 `https://acer名稱.tail9e5f91.ts.net`。
2. **Mac**：關掉舊網址，避免連到停掉的 Mac。
   ```bash
   /Applications/Tailscale.app/Contents/MacOS/Tailscale serve --https=443 off
   ```
3. **iPhone**：主畫面舊的 Michael 刪掉。用 Safari 開新網址，再「分享 → 加入主畫面」。

## 7. 專屬聲音（使用者已決定延後；以下僅供日後參考）

Mac 版用的 MLX 只能在 Apple 晶片上跑，Acer 要改用官方的 PyTorch 版（`scripts/voice/qwen_server_cuda.py`，**還沒在 Acer 實測**，第一次建議請 Claude Code 在 Acer 上一起做）：

```bash
nvidia-smi                                    # 先確認 WSL 看得到顯卡
python3 -m venv ~/michael-voice/qwen-cuda
~/michael-voice/qwen-cuda/bin/pip install -U qwen-tts soundfile
bash ~/michael-agent/scripts/acer/install-services-wsl.sh   # 偵測到環境就會加上聲音服務
```

- **模型會在第一次啟動時下載**：1.7B 約 4.5 GB，0.6B 約 2.5 GB，來源是 Hugging Face 的 Qwen 官方模型。
- **顯卡專用記憶體小於 8 GB**（例如 GTX 1650 只有 4 GB）時改用 0.6B：
  1. 執行 `systemctl --user edit michael-voice.service`，加入下面兩行：
     ```ini
     [Service]
     Environment=MICHAEL_VOICE_MODEL=Qwen/Qwen3-TTS-12Hz-0.6B-Base
     ```
  2. 執行 `systemctl --user restart michael-voice.service`。
- **聲音服務沒開或失敗時**：網頁與 Telegram 會自動改用 Edge 語音，不影響使用。

## 8. 驗收清單

- [x] Acer 網頁與 Mac 經 Tailscale 網址能文字對話；連續兩句可記住臨時驗證詞
- [x] Telegram 在 Acer 上回覆，重開機登入後只回一則 `TG_REBOOT_OK`；網頁與 Telegram 的即時對話目前分開，跨入口同段對話待改用 gateway 連線
- [x] iPhone Safari 開 Acer 網址，正確回想 Mac 網頁先前給的驗證詞 `BLUEKITE73`；語音功能延後
- [x] 行事曆、郵件、提醒、新聞、台股面板在 Acer 重開登入後由使用者確認正常；到價提醒實際推送仍待驗證
- [x] 使用者在提醒面板確認叫起床、盤前早報、郵件摘要、傍晚新聞四個排程都在且已啟用；`hermes -p michael cron list` 已核對四個工作目錄為 Acer 專案
- [x] Acer Ubuntu 時區為台灣時間；一次性 Telegram 測試提醒已送達。10/23 郵件摘要與傍晚新聞的定點執行紀錄為 `ok`
- [x] Mac／Acer 程式碼接到同一個私人 GitHub `main`；Mac 推送、Acer 快轉拉取及無變更推送已實測，Acer 舊 `master` 保留切換前修改。執行資料不經 Git 同步，見 `docs/code-sync.md`
- [x] 10/24 單次診斷腳本分別手動執行原叫起床與原盤前早報任務，Hermes 新紀錄均為 `completed`、最新狀態均為 `ok`；使用者確認 10:51／10:53 的 Telegram 訊息都收到。週六早報只驗證休市分支；10/23 舊補跑警告待下次準時執行清除
- [ ] 下次平日 07:00 叫起床、08:30 盤前早報準時收到，並驗證下一個交易日的完整早報
- [x] Acer 重開機、登入 Windows 後，網頁與 Telegram 自動恢復（使用者實測 `REBOOT_OK` 和 `TG_REBOOT_OK`）；使用者已接受登入後恢復為 24/7 驗收範圍；排程實際送達另待驗證

## 回到 Mac（萬一 Acer 出問題）

在 Mac 的專案資料夾執行下面三段：

```bash
hermes gateway start
./scripts/install-autostart.sh
./scripts/install-pricewatch.sh
./scripts/install-morning-wake.sh
./scripts/install-voice.sh
```

```bash
/Applications/Tailscale.app/Contents/MacOS/Tailscale serve --bg --https=443 http://127.0.0.1:8700
```

同時在 Acer 執行 `bash ~/michael-agent/scripts/acer/install-services-wsl.sh --uninstall`，避免兩台同時回 Telegram。

## 給之後在 Acer 接手的 Claude Code

- 先讀 `HANDOFF.md`、`AGENTS.md`，確認目前是在 Acer 的 WSL、專案在 `~/michael-agent`、profile 在 `~/.hermes/profiles/michael`。
- Mac 專用、在 Acer 不用的檔案：`scripts/install-*.sh`（launchd）、`scripts/msgreader/`、`scripts/voice/qwen_server.py`（MLX）。Acer 用 `scripts/acer/*` 與 `scripts/voice/qwen_server_cuda.py`。
