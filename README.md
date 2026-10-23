# Michael Agent

> **2026-10-23 搬遷狀態：** Michael 已移至 Acer 的 WSL2，Mac 與 iPhone 已透過 Acer 的 Tailscale 網址使用網頁；Telegram 由 Acer 回覆。網頁跨裝置共用模型對話上下文，但 Telegram 與網頁的即時對話仍分開。音檔未搬。下方「目前已核實的狀態」與「建置順序」保留早期紀錄，最新驗收和剩餘工作請看 [交接紀錄](HANDOFF.md) 與 [Acer 搬遷步驟](docs/acer-migration.md)。

## 專案目標

Michael Agent 是以 Hermes Agent 為核心的個人助理。先在 Mac 開發與測試，之後搬到舊 Acer Windows 筆電長時間運行；Mac 和 iPhone 作為使用端。

長期目標是協助日常任務、資料蒐集、提醒與金融市場資訊監看。每項新能力都需確認可用的連接方式與授權範圍。金融功能只讀取、整理、監看及提醒，不接交易或下單權限。

## 已確認的使用方式

- 第一個聊天入口改為 Hermes 現成網頁；日後再做 Michael 專屬、可登入的網頁。暫不接通訊軟體。
- 希望 ChatGPT 入口與 Michael 網頁共用重要記憶及任務狀態；這需要另做連接與驗證。
- 希望將來有藍色呼吸燈風格介面。即時通話、打斷功能及本人聲音複製暫緩；第一階段可先用文字，必要時使用便宜的語音訊息。
- 可在 Mac 本機製作，不需先租雲端主機。從外網連入的介面留待相應功能開發時處理。
- 最終由 Windows 筆電運行同一個 Michael；Mac 和 iPhone 透過安全的網頁入口連到它。Windows 主機關機或斷網時，服務也會中斷。

## 目前已核實的狀態

- 專案位置：`/Users/apple/michael-agent`（2026-10-17 由 `~/Documents/ChatGPT/michael agent` 搬出，以便開機自動啟動；Codex App 需改指到新位置）。私人 GitHub 庫 `zachary251217/michael-agent` 已建立，但截至 2026-10-15 未確認有專案檔案上傳；Mac 本機 Git 沒有提交或遠端設定。Mac 與 Acer 之間尚未建立持續同步。
- Mac 已安裝 Hermes Agent 穩定版 `v0.21.6+509.gf925b01`；這次沒有重裝。
- 已建立獨立的 Hermes `michael` profile；既有 `ai-study` profile 未被改動。
- 已在 `michael` profile 指向此專案資料夾，並寫入 Michael 的角色設定；`AGENTS.md` 保存其目標、階段與工作邊界。
- `michael` profile 已透過瀏覽器授權連上 ChatGPT／Codex 訂閱，預設模型為 `gpt-6-sol`。2026-10-10 已完成一次 Hermes 文字問答測試，Michael 正確回答身分及金融任務不得下單。此測試只證明單次文字對話可用。
- 已在 Mac 啟動 Michael 專用的本機 Hermes 網頁，並從網頁發送訊息、收到文字回覆。此網頁目前只在 Mac 本機可開啟，尚未設定帳號登入、開機自啟或手機遠端連線。
- Gateway 尚未啟動；提醒與跨入口記憶都**尚未驗證可用**。
- 舊 Acer 筆電由使用者回報為 Windows 11 家用版 26H2、64 位元作業系統、Intel Core i5-11400H、24 GB 記憶體、約 397 GB 可用空間，接電時可設定不自動休眠。這些規格尚未在 Acer 上由本專案實測安裝與運行。
- Mac 上目前只有三筆 Hermes 測試對話，尚未建立日常記憶或提醒。Windows 搬遷採用重新建立 `michael` profile、複製此專案規則、重新授權 Codex 的方式；避免直接搬入 Mac 路徑、快取及舊登入憑證。

## 在 Acer 取得專案材料

先將這個 Mac 專案資料夾傳到 Acer，然後在 Codex 新增本機專案並選取該資料夾。可用本機 `michael-agent-transfer.zip` 作一次性搬移；若改用私人 GitHub 庫 `zachary251217/michael-agent`，須先確認檔案已安全上傳。目前 Mac 本機 Git 沒有遠端設定，不能假定兩台電腦已同步。Hermes 安裝、工作目錄和 Codex 模型登入仍需在 Windows 上另外完成。

## 建置順序與驗收

1. **模型與文字對話**：選定 Hermes 模型接法並完成授權；驗證 Michael 能回答文字問題，記錄實際用量。
2. **個人設定與資料**：定義簡短偏好、任務與提醒資料；驗證新增、修改、刪除後讀取一致。Hermes 各入口的對話 session 不等於即時共用的任務資料庫。
3. **Windows 搬遷**：在 Windows 安裝 Hermes，建立獨立 `michael` profile，複製此專案的 `AGENTS.md` 和 `profile/SOUL.md` 角色設定，將工作目錄設為 Windows 上的專案位置，重新授權 Codex；驗證 Windows 本機文字對話。若 Mac 後續產生需要保留的記憶或對話，搬遷前重新評估匯出範圍。
4. **網頁遠端入口**：在 Windows 啟動 Michael 網頁，設定僅供本人使用的安全連線與登入；驗證 Mac 和 iPhone 都能連到 Windows 上同一個 Michael。
5. **主動提醒**：設定一次性及週期性任務；驗證通知送達與重啟後保留。
6. **擴充能力**：依使用者提供的軟體清單，逐項接入行事曆、文件等工具；金融資料來源須標示來源與時間，維持唯讀。
7. **ChatGPT 與視覺／語音入口**：另行連接共用任務資料並測試；即時語音和複製聲音保持暫緩狀態。

## 下一步需要決定

- Windows 上的安裝、登入及重啟測試仍待實機執行；需要先確認如何在 Acer 筆電上操作這個專案。
- 第一批允許 Michael 使用的軟體與每項權限；目前不預設任何帳號存取權。
- 第一批要監看的市場、標的、更新頻率與提醒條件。

## 費用與資料邊界

Hermes 軟體本身可免費使用；模型、語音、特定市場資料及日後選用的連線服務可能另外計費。API 金鑰、登入憑證、私人錄音與個人資料不寫入此儲存庫。外部服務的接入、資料傳送與付費方案在實作前逐項確認。
