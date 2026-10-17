# Michael Agent 交接紀錄

更新日期：2026-10-16（Asia/Taipei）

## 目前任務規劃與進度（2026-10-16 起）

規則：依序一次只做一項；每項需使用者實測並確認通過，才標為「已完成」並進入下一項。憑證只放 Hermes `michael` profile，不進儲存庫；金融功能維持唯讀。

| # | 項目 | 狀態 |
|---|---|---|
| 1 | 網頁頁面樣式調整 | **改版設計確認中**：使用者要求改成參考影片（Friday／Jarvis 式 HUD）的風格，並另做手機版頁面；樣式須先經使用者確認才動網站 |
| 2 | Telegram 實測（allowlist 僅本人） | 未開始；先前已設好 allowlist 並有一次實機回覆紀錄，待使用者確認 |
| 3 | 網頁麥克風實測 | 未開始；已知問題：伺服器紀錄出現一次 `av.error.EOFError`（錄音檔為空或截斷），待此項處理 |
| 4 | Google 行事曆授權與讀取 | 未開始；OAuth 已完成、日曆唯讀查詢成功，待使用者確認 |
| 5 | Notion 連線測試 | 未開始；需使用者分享測試頁面 |
| 6 | `.env` 清理（QQ_* 已移除；SIGNAL_* 待決定） | 未開始 |
| 7 | 常駐啟動（launchd） | 未開始 |
| 8 | 網頁功能補完：行事曆 → 提醒 → 台股到價提醒 → 郵件 | 未開始 |

### 第 1 項：網頁樣式調整紀錄

- 只改 `web/static/index.html` 的 CSS 與 viewport meta，`<script>` 內 JS 未變動；沿用既有色彩變數，新增版面變數 `--panel`。
- 寬螢幕（≥1000px）開啟側邊面板時，人像、選單、字幕、輸入列與連線燈改置於左側剩餘空間中央，不再被面板遮住；1000–1279px 選單同時縮小至 0.86。較窄螢幕面板覆蓋時背景加暗。
- 面板改為不透明漸層底（手機版不再透出底下人像），台股表格欄名對齊、股票名稱與代號不斷行，按鈕列可換行，手機寬度無橫向捲動（實測最寬元素 359px／375px）。
- 新增軌道虛線（緩慢旋轉，reduced-motion 時停止）、待接通標籤移到按鈕外緣、輸入列聚焦發光、鍵盤焦點外框、iPhone 安全區域留白。
- `web/server.py` 為非 API 回應加上 `Cache-Control: no-cache`，避免瀏覽器沿用舊版頁面；**已快取舊版的瀏覽器需強制重新整理一次（⌘⇧R）**。
- **2026-10-16 改版方向（設計確認中，尚未改網站）**：使用者已選定：主色依狀態切換（待命藍、思考／說話琥珀金）；**不使用人像**，說話動畫為光球依音量脹縮並送出漣漪；功能按鈕改為「行星環繞」：小光球沿三條傾斜橢圓軌道公轉，後半圈縮小變暗並被主光球遮住；桌機滑鼠進入軌道區減速、停在行星上即停止並放大，手機按住時暫停；底部只留輸入框；手機版不用方格，改為半透明圓弧邊框（股價小卡、對話卡、輸入框、底部面板）；光球與行星改為外部假光源從斜上方（左上、偏高，約 36%／18%）打光：受光點高光、往背光面漸暗、受光側細亮邊、背光側內陰影、較明顯的柔和流動光紋、光源輕微擺動；行星縮小（桌機 22px、手機 16px 不顯示圖示）；行星只在待命時公轉，思考／說話時沿各自軌道快速移到主星左右兩側（左：對話／新聞／台股，右：郵件／提醒／行事曆），回到待命再從原地緩緩加速公轉；桌機卡片與輸入框也改為半透明圓弧邊框；資訊卡第一版以 Claude Code 提出的範圍為準；手機另做獨立頁面，手機開啟自動導向並可切換回桌機版。設計預覽為暫存檔（桌機／手機兩頁，以本機 8701 埠提供），**等使用者最後確認後才改 `web/`**。

## 使用者已確認的目標

- 名稱為 Michael Agent，以 Hermes Agent 為核心，逐步發展成日常助理、資料蒐集與金融市場監看助理。
- 最終在舊 Acer Windows 筆電長時間運行；Mac 與 iPhone 都能使用同一個 Michael。第一個入口選 Hermes 現成網頁；日後再做帶登入功能的專屬網頁。
- 重要記憶與任務狀態希望能跨網頁、Mac、iPhone 和未來 ChatGPT 入口共用。現階段尚未設計或驗證共用資料層。
- 金融功能只讀取、整理、監看、比較及提醒，不下單、不轉帳、不取得交易權限。
- 藍色呼吸燈介面、即時可打斷語音通話與本人聲音複製暫緩。現階段先做文字；語音若需要，先接受便宜的合成聲音。
- 使用者尚未列出第一批允許接入的軟體、金融標的、監看頻率與提醒條件。

## 已完成與證據範圍

1. **Mac 專案**：此資料夾在 Mac 的 Codex 中是獨立專案。實際檔案為 `README.md`、`AGENTS.md`、`profile/SOUL.md`，以及本交接文件；目前沒有應用程式程式碼。
2. **Mac Hermes**：本機有獨立的 `michael` profile，與其他 profile 分開。2026-10-15 讀取其非機密設定，看到 `openai-codex` provider、`codex_responses` API mode、預設模型 `gpt-6-sol`，工作目錄指向這個 Mac 專案資料夾。Hermes 執行資料位於 `~/.hermes/profiles/michael/`，不在儲存庫；不要複製其中的 `.env`、授權、資料庫、快取或紀錄。
3. **Mac 文字測試**：先前在 2026-10-10 完成一次 Hermes 文字問答，Michael 回答了身分與金融不得下單的要求；也從 Hermes 本機網頁傳送測試訊息並收到文字回覆。這是當時的單次測試，不代表目前程序持續運行，或 Windows／手機已可用。
4. **Acer 規格**：使用者回報 Windows 11 家用版 26H2、64 位元、Intel Core i5-11400H、24 GB RAM、約 397 GB 可用空間，可設定不自動休眠。尚未從 Acer 實機核對、安裝 Hermes 或測試。
5. **跨電腦檔案**：Mac 專案的 Git 沒有提交與遠端設定。GitHub 帳號中可見私人庫 `zachary251217/michael-agent`，但尚未確認任何專案檔案已上傳；不能當成同步完成。Mac 曾產生一次性 ZIP 作為搬移材料，該 ZIP 被 `.gitignore` 排除，內容不能作為後續進度的唯一來源。

## 2026-10-15 Claude Code 在 Mac 上的進度

使用者決定：先在 Mac 把功能與個性做好、裝齊 skill，最後再部署到 Acer。已確認需求：專業管家型個性；能力包含派工給 Codex／Claude Code、LINE 派發任務、語音對話、台股監看、Google 行事曆與提醒、資料蒐集、郵件與筆記。

已完成並在 Mac 實測：

1. **個性**：`profile/SOUL.md` 改為專業管家型，已同步到 `~/.hermes/profiles/michael/SOUL.md`（舊版備份在 profile 的 `backups/`）。實測回答語氣與來源標示符合。
2. **工具選擇規則**：`AGENTS.md` 新增「能力與工具選擇」段落。
3. **台股**：新增本專案自製 skill `skills/finance/tw-stock/`（證交所／櫃買中心官方資料，可用中文名稱查詢、盤中即時、最近收盤），已複製到 profile 的 `skills/finance/tw-stock`。另安裝官方 `stocks` skill（Yahoo，美股／加密貨幣／歷史資料）。實測 Michael 會用證交所資料回答台積電股價。
4. **語音**：安裝 Hermes 的 `voice`、`messaging`、`edge-tts` 擴充。設定 TTS 為 Edge（`zh-TW-YunJheNeural`，免費）、STT 為本機 faster-whisper `small`、語言 `zh`。Hermes 釘選的 `edge-tts==7.2.7` 被微軟回 403，已在 Hermes venv 內手動升級到 7.3.1 後可用；**`hermes update` 可能把它降回 7.2.7，需要重新檢查**。實測 Michael 產生中文語音，Whisper 轉回文字正確。

### 2026-10-15 後續：訊息入口改用 Telegram

使用者決定訊息入口改用 Telegram，LINE 留待之後再接。筆記選定 Notion。

已完成（Mac）：

- **Telegram 外掛核對**：Hermes 內建 `plugins/platforms/telegram`（未修改 Hermes 原始碼）。預設用輪詢（polling）收訊，**不需要公開 HTTPS 網址**；設定項為 `TELEGRAM_BOT_TOKEN`、`TELEGRAM_ALLOWED_USERS`、`TELEGRAM_HOME_CHANNEL`。
- **Codex CLI**：以 Hermes 自帶的 npm 安裝 `@openai/codex` 0.162.1 到 `~/.local`；Mac 沒有系統 Node，`~/.local/bin/codex` 改為呼叫 Hermes 自帶 Node 的啟動腳本（Hermes 更新 Node 版本後路徑需調整）。沿用既有 ChatGPT 登入，實測 `codex exec` 可回覆。
- **Claude Code CLI**：以官方安裝程式安裝 2.1.300 到 `~/.local/bin/claude`；**尚未登入**。

下一步（需使用者操作，完成後才可驗證）：

1. **Telegram**：使用者透過 @BotFather 建立 bot，自行把 token 寫入 profile 的 `.env`（`hermes -p michael gateway setup`），並設定允許名單為自己的 user ID。之後由 Claude Code 啟動 gateway、實機文字測試並記錄模型用量。**Telegram 尚未驗證可用。**
2. **Claude Code 登入**：使用者執行 `claude auth login`。
3. **Google**：目前 `NOT_AUTHENTICATED`。需使用者在 Google Cloud 建立 Desktop OAuth client 並下載 JSON，再由 Claude Code 執行 `setup.py --client-secret`、產生授權網址、交換授權碼。Token 存在 profile 內，不進儲存庫。
4. **Notion**：使用者在 notion.so/my-integrations 建立 integration，自行將 `NOTION_API_KEY` 寫入 profile 的 `.env`，並把要用的頁面分享給該 integration。

### 2026-10-16：網頁 MVP、Telegram 與 API 連線

已完成並在 Mac 實測：

- **Hermes gateway**：Hermes 改為「一台主機一個 gateway」，由預設 profile 的 `hermes gateway run` 服務所有 profile（含 michael）。本機 API 監聽設在預設 profile 的 `~/.hermes/.env`（`API_SERVER_HOST=127.0.0.1`、埠 8642）；michael 透過 `/p/michael/v1/...`，用 michael `.env` 內自己的 `API_SERVER_KEY` 驗證。實測一次簡單對話約 17.6k tokens。
- **Telegram**：bot 為 `@michael_butler_bot`，token 經 `getMe` 驗證有效，gateway 已以 polling 連上。`TELEGRAM_ALLOWED_USERS` 目前為空（使用者 ID 被誤貼覆蓋），**尚未完成實機文字測試**。
- **`.env` 整理**：備份在 profile 的 `backups/env.2026-10-16.bak`；移除誤寫的 `QQ_*` 四行（含 `QQ_ALLOW_ALL_USERS`）。`SIGNAL_*` 設定原本就在，但本機沒有 signal-cli，gateway 每 30 秒記一次連線失敗，無其他影響，待使用者決定是否移除。
- **Claude Code CLI**：使用者已登入（Pro），`claude -p` 實測可回覆。
- **Notion**：金鑰有效（integration 名稱 michael agent），但尚未分享任何頁面。
- **Google**：2026-10-16 完成 OAuth（Gmail 讀取／寄送／修改、日曆、Drive、Docs、Sheets、聯絡人唯讀），token 在 profile 的 `google_token.json`（權限 600，不進儲存庫）。唯讀實測：日曆查詢成功（未來 7 天 0 筆）、Gmail 未讀搜尋成功。寄信與新增／刪除行程尚未測試，且依 skill 規則須先經使用者確認。網頁的行事曆／郵件面板仍是假按鈕，尚未接上。
- **Telegram 允許名單**：已設 `TELEGRAM_ALLOWED_USERS` 與 `TELEGRAM_HOME_CHANNEL` 為使用者本人 ID，gateway 重啟後 `telegram connected (profile: michael)`。2026-10-16 13:42 實機測試：使用者傳「tsmc現在股價」，Michael 用 terminal 執行台股查詢後回覆（23.6 秒、3 次模型呼叫、輸入 62,367／輸出 554 tokens，其中約 66% 命中快取）。gateway 記錄 `response ready`，無傳送錯誤；是否確實送達以使用者確認為準。
- **網頁 MVP**（`web/`，只在本機 127.0.0.1:8700，無登入）：`./web/start.sh` 啟動，需先執行 `hermes gateway run`。中央人像（`web/static/michael.jpg`，使用者提供並確認有權使用）有呼吸與依語音音量發光；選單環繞人像。已實測：文字對話（串流）、Edge TTS 語音回覆、Whisper 轉文字 API、台股自選股、新聞蒐集與驗證（4 個來源交叉比對、標示驗證狀態）。行事曆、提醒、郵件與台股到價提醒為「即將推出」假按鈕。瀏覽器麥克風錄音尚未由使用者實測。
- **tw-stock 修正**：Python 3.13+ 的嚴格憑證檢查會拒絕證交所憑證，已只關閉 `VERIFY_X509_STRICT`（仍驗證憑證鏈與主機名）；盤中成交價欄位空白時改報最佳買賣價，不當作成交價。

注意：新聞研究一次約 4 次以上模型呼叫、每次約 88k tokens 輸入，花費明顯高於一般對話。

尚待使用者操作或決定（較早紀錄）：

- **LINE**（待 LINE 重新接入）：Hermes 內建 LINE 外掛（`plugins/platforms/line`）。需使用者自行建立 LINE 官方帳號與 Messaging API channel，取得 channel access token 與 channel secret，並提供公開 HTTPS webhook（例如 Cloudflare Tunnel）。憑證只存在 profile 的 `.env`，不得寫入本儲存庫。
- **Google**：`google-workspace` skill 已存在，尚未完成 Google OAuth 授權。
- **Codex／Claude Code CLI**：Mac 上未安裝 `codex`、`claude` 指令；skill 已存在，需安裝並登入才能派工。
- **筆記**：Notion 或 Obsidian 待選。
- 日誌出現 `openai-codex requested but no Codex OAuth token found`（輔助模型，用於對話壓縮），主對話正常；可能需要重新執行 `hermes model` 授權。

## 尚未完成／不可宣稱可用

- Acer 上的 Codex 專案、Hermes 安裝、`michael` profile、模型登入與文字測試。
- 安全的遠端網頁入口、Mac／iPhone 連到 Acer 的端到端測試、網頁登入保護。
- 主動提醒、開機自啟、斷線重連、重啟後資料保留。
- 跨入口共用記憶或任務資料、ChatGPT 入口、金融資料來源與監看流程。
- 即時語音、本人聲音複製、專屬視覺介面。

## 建議 Claude Code 接續順序與驗收

1. **確認執行位置與檔案來源**：在 Acer 核對專案資料夾包含本文件、`AGENTS.md` 和 `profile/SOUL.md`；確認這不是只登入同一 Codex 帳號卻沒有複製檔案。驗收：Acer Codex 能讀取這些文件。若要讓兩台電腦都編輯，先確定私人 Git 的同步方式，避免把兩份分歧的檔案誤當同一份。
2. **Windows 本機文字能力**：在 Acer 核對 Hermes 官方安裝來源與目前 Windows 支援方式，安裝後建立獨立 `michael` profile，把工作目錄指向 Acer 專案資料夾並重新授權模型。驗收：Acer 本機可以完成文字問答；不能沿用 Mac 的 OAuth 憑證檔。
3. **單一運行主機**：以 Acer 作為 Michael 的主要運行處，先確認網頁只在本機可用，再設定經驗證的安全遠端連線。驗收：Mac 和 iPhone 各自連到 Acer 上同一個 Michael；Acer 重啟後重新檢查。避免把 Hermes 本機網頁直接裸露到公網。
4. **資料與提醒**：先和使用者定義需共用的資料與第一批提醒，再選最小的持久化方案。驗收：跨裝置讀取一致、提醒實際送達、重啟後仍存在。
5. **擴充能力**：每接一個軟體或資料來源，都先確認帳號、權限、費用與資料外傳範圍；對金融資料記錄來源與取得時間。驗收每個能力後才寫入「已可用」。

## 重要邊界與待確認事項

- 使用者希望「全方位管家」，但這是長期目標；尚未接入的能力不可模擬成已執行。
- Mac 與 Acer 各自運行一份 Hermes 不會自動共享記憶。Codex 同帳號也不會自動把本機專案資料夾同步到另一台電腦。
- 要先問清楚 Claude Code 將在 Mac 還是 Acer 上執行；若在 Acer，須先完成檔案搬移或私有庫同步。
- 本交接文件沒有任何憑證。實際認證一律在目標主機上重新完成。
