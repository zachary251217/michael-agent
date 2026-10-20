# Michael 搬到 Acer（WSL2）步驟

使用者 2026-10-21 的決定：Acer 用 **WSL2（Windows 裡的 Ubuntu）**、檔案用 **Tailscale 直接傳**、對話紀錄與記憶**全部搬**。

搬完後 Michael 改由 Acer 24 小時執行；Mac 上的 Michael 停掉，Mac 和 iPhone 都改連 Acer。

| 會搬過去 | 不會搬（要在 Acer 重做） |
|---|---|
| 專案（含全部提交紀錄）、個性 SOUL.md、設定、記憶、Telegram／網頁對話紀錄、提醒排程、技能、自選股與到價提醒、專屬聲音的錄音 | Codex 登入（重新登入）、Mac 專用的保持清醒與早上喚醒（Acer 設成永不睡眠就不需要）、手機訊息收集（只能在 Mac） |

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
   ```
   `memory` 讓 WSL 最多用 16 GB（Acer 共 24 GB）；`vmIdleTimeout=-1` 讓 WSL 不會因為閒置自己關掉。
4. 在 PowerShell 執行 `wsl --shutdown`，再重新打開 Ubuntu。

## 3. WSL 裡安裝 Hermes 與工具（約 10 分鐘）

```bash
sudo apt update && sudo apt install -y git curl ffmpeg sqlite3 python3 python3-venv
curl -fsSL https://hermes-agent.nousresearch.com/install.sh | bash
source ~/.bashrc
```

裝完先**不要**在 Acer 設定 Telegram，第 5 步會用搬過去的設定。

## 4. 在 Mac 打包、傳到 Acer、還原（正式切換，約 15 分鐘）

> 從這一步開始 Mac 上的 Michael 會停止；做完第 5 步前，Telegram 與網頁會暫停一下。

**在 Mac（專案資料夾）**：

```bash
./scripts/acer/export-from-mac.sh --stop
```

它會先停掉 Mac 上的 Michael，再在 `~/michael-transfer/` 產生三個檔案，最後印出傳檔指令，照著執行：
- `michael-data-*.tar.gz`
- `michael-secrets-*.tar.gz`
- `restore-on-acer.sh`

```bash
/Applications/Tailscale.app/Contents/MacOS/Tailscale file cp ~/michael-transfer/michael-data-*.tar.gz ~/michael-transfer/michael-secrets-*.tar.gz ~/michael-transfer/restore-on-acer.sh <Acer名稱>:
```

`<Acer名稱>` 用 `tailscale status` 查。Acer 的 Windows 會把檔案放到「下載」資料夾。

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

**刪掉憑證包**：Windows「下載」裡和 `~/` 的 `michael-secrets-*.tar.gz` 都刪掉；Mac 的 `~/michael-transfer/` 也整個刪掉。

**讓 Acer 開機登入後自動啟動 WSL**（Windows PowerShell，一次就好）：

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

## 7. 專屬聲音（Acer 顯卡版）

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

- [ ] Telegram 傳「你好」有回覆；問「我剛剛在網頁說的測試代號是什麼？」記得「藍鯨七號」（確認對話紀錄有搬過來）
- [ ] iPhone 主畫面新圖示能打開，按住大球說話、通話模式、語音回覆正常
- [ ] 行事曆、郵件、新聞頁、台股與到價提醒面板正常
- [ ] `hermes -p michael cron list` 有 4 個排程：叫起床、盤前早報、郵件摘要、傍晚新聞，路徑都是 `/home/...`
- [ ] 隔天平日 07:00 叫起床、08:30 盤前早報準時收到
- [ ] Acer 重開機、登入 Windows 後，以上都自動恢復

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
