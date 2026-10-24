# Michael Agent 交接紀錄

更新日期：2026-10-24（Asia/Taipei）

## 2026-10-23 Acer 搬遷實況（以下舊紀錄保留為歷史，不代表目前仍在 Mac 執行）

- 使用者指定音檔先不搬。專案、Hermes `michael` profile、設定、對話與憑證已還原到 Acer 的 `/home/userzachary1112/michael-agent`；Codex 訂閱在 Acer 重新登入。重開機登入後的網頁與 Telegram 已驗證；Mac 遷移憑證壓縮檔與 Acer「下載」中的兩個壓縮檔已刪除；四個既有排程在提醒面板顯示已啟用，實際到點送達尚未驗證。
- Acer 的 Windows Tailscale Serve 入口是 `https://laptop-cg5kfebn.tail9e5f91.ts.net/`，代理 WSL 的 `127.0.0.1:8700`；Mac 已實測首頁 HTTP 200、Hermes 健康狀態正常、網頁連續對話可記住上一句。Mac 舊 Serve 已關閉。iPhone Safari 已實機讀到 Mac 網頁先前的驗證詞 `BLUEKITE73`；重開 Acer 並登入 Windows 後，iPhone 網頁與 Telegram 分別通過 `REBOOT_OK`、`TG_REBOOT_OK` 測試。使用者確認 24/7 的驗收範圍是「登入 Windows 後自動恢復」，不要求停在登入畫面時可連。
- 網頁改用持久化的 API 專屬對話 ID（`web/data/.chat-session-id`），各裝置連同一個 Acer 網頁時共用模型上下文；各瀏覽器畫面紀錄仍分開。Telegram 與網頁的即時對話尚未共用。Hermes OpenAI 相容 API 不允許接管 Telegram 擁有的 session；原先從 `state.db` 取 Telegram session ID 再用 `X-Hermes-Session-Id` 的方法在 Acer 反覆出現 `RuntimeStoreError: permission_denied`。要同段對話須改用 gateway WebSocket；舊 Telegram 對話仍保留。
- 使用者已確認 Acer 重開登入後的行事曆、郵件、提醒、新聞、台股面板正常。Acer `michael-web.service` 已跑文字對話；語音辨識套件 `faster_whisper` 未安裝，專屬聲音尚未搬。金融功能只監看、整理、提醒，不接下單。
- 2026-10-23 晚上，Mac 與 Acer 已接入同一個私人 GitHub `zachary251217/michael-agent` 的 `main`。Mac 推送、Acer 快轉拉取與無變更推送均實測成功，兩邊曾核對到同一個提交 `f3aaa29`；Acer 切換前的修改保留在本機舊 `master` 分支。此流程只同步程式碼與文件，不同步 `~/.hermes/`、`web/data/`、憑證或音檔；編輯方法見 `docs/code-sync.md`。
- 2026-10-24 已核對 Mac Codex 的「michael agent」本機專案主要資料夾改為 `/Users/apple/michael-agent`，專案清單辨識為 Git 倉庫；使用者確認 Acer Codex 能打開 `/home/userzachary1112/michael-agent` 並看到專案檔案。兩台 Codex 各編輯自己的 Git 副本，提交／拉取流程見 `docs/code-sync.md`。
- 2026-10-24 Mac 遷出收尾：`hermes -p michael gateway stop` 已將 Mac 的 `michael` profile 停駐（`~/.hermes/profiles/michael/gateway.parked` 存在）；共享 gateway 的 `served_profiles` 只剩 `default`、`ai-study`。Mac 的 `local.michael.web`、`voice`、`pricewatch`、`marketawake`、`morningwake` 五個 LaunchAgent 已停用並卸載，`ai.hermes.gateway` 仍運行以保留其他 profile。從 Mac 經 Tailscale 查 Acer `/api/health` 回 `{"hermes":true}`。Mac 本機 Michael 是備份，不要同時解除停駐或啟用舊服務；需回切時先在 Acer 停止 Michael，再執行 `hermes -p michael gateway start` 並逐項恢復 Mac LaunchAgent。
- Acer Ubuntu 的 `date` 顯示台灣時間，Cron 紀錄也使用 `+08:00`。一次性測試提醒由使用者確認 Telegram 收到；郵件摘要與傍晚新聞在 10/23 的定點執行紀錄為 `ok`。10/24 10:51 使用單次診斷腳本執行原叫起床任務（執行 `3ff116b8`），10:53 執行原盤前早報任務（執行 `d81139a2`），兩次 CLI 結束碼為 0，Acer 網頁的排程狀態均為 `ok`，使用者確認 Telegram 分別收到完整叫起床訊息與休市訊息。10/23 盤前早報曾有一筆 `delivery_queued` 舊紀錄，另一次直接觸發因執行權歸屬失效而丟棄；10/24 的新成功紀錄已取代最後狀態。10/23 兩項補跑延遲警告仍須等下次準時執行清除。平日早上定點送達及交易日完整早報尚待驗收。

## 目前任務規劃與進度（2026-10-16 起）

規則：依序一次只做一項；每項需使用者實測並確認通過，才標為「已完成」並進入下一項。憑證只放 Hermes `michael` profile，不進儲存庫；金融功能維持唯讀。

| # | 項目 | 狀態 |
|---|---|---|
| 1 | 網頁頁面樣式調整 | **已完成**（2026-10-17：使用者確認設計並表示改完即結束此項；Claude Code 已實測桌機與手機） |
| 2 | Telegram 實測（allowlist 僅本人） | **已完成**（2026-10-17：使用者確認兩則訊息都收到正確回覆） |
| 3 | 網頁麥克風實測 | **已完成**（2026-10-17 17:11：使用者表示語音試用完畢；17:09 網頁對話回覆正常，額度恢復後無錯誤） |
| 4 | Google 行事曆授權與讀取 | **已完成**（2026-10-18：使用者新增測試行程，Michael 讀取正確） |
| 5 | Notion 連線測試 | **已完成**（2026-10-18：使用者以自己的頁面實測無誤） |
| 6 | `.env` 清理（QQ_* 已移除；SIGNAL_* 已刪除） | **已完成**（2026-10-18：使用者確認；NOTION_API_TOKEN／NOTION_KEYRING 不影響使用，依使用者決定保留） |
| 7 | 常駐啟動（launchd） | **已完成**（2026-10-18：使用者重開機驗收，網頁與 Telegram 皆不需手動開終端機即可使用） |
| 插隊 | 個性設定與專屬聲音（A 個性表單 → SOUL.md；B 開源自訂聲音） | **A 已完成**（2026-10-18 使用者看過 5 個情境回覆並在 Telegram 試過，回覆「可以沒問題」）；**B 進行中**（等使用者錄音與 Qwen 0.6B 決定） |
| 8 | 網頁功能補完：行事曆 → 提醒 → 台股到價提醒 → 郵件 | **進行中**（桌機優先；8-1 行事曆已完成，8-2 提醒待 10/19 07:00 實際送達驗收；8-3 到價提醒＋盤前早報已實作、待 10/19 驗收；8-5 新聞：獨立新聞頁（附照片）、18:00 摘要、盤前早報追蹤主題已上線，待使用者使用驗收；行事曆新增已上線，待實際新增一筆驗收；8-4 郵件已完成（10-18 使用者在主對話確認測試完畢；21:00 摘要首次實際推送待今晚確認）） |

### 第 1 項：網頁樣式調整紀錄

- 只改 `web/static/index.html` 的 CSS 與 viewport meta，`<script>` 內 JS 未變動；沿用既有色彩變數，新增版面變數 `--panel`。
- 寬螢幕（≥1000px）開啟側邊面板時，人像、選單、字幕、輸入列與連線燈改置於左側剩餘空間中央，不再被面板遮住；1000–1279px 選單同時縮小至 0.86。較窄螢幕面板覆蓋時背景加暗。
- 面板改為不透明漸層底（手機版不再透出底下人像），台股表格欄名對齊、股票名稱與代號不斷行，按鈕列可換行，手機寬度無橫向捲動（實測最寬元素 359px／375px）。
- 新增軌道虛線（緩慢旋轉，reduced-motion 時停止）、待接通標籤移到按鈕外緣、輸入列聚焦發光、鍵盤焦點外框、iPhone 安全區域留白。
- `web/server.py` 為非 API 回應加上 `Cache-Control: no-cache`，避免瀏覽器沿用舊版頁面；**已快取舊版的瀏覽器需強制重新整理一次（⌘⇧R）**。
- **2026-10-17 HUD 改版已上線**：`web/static/index.html`（桌機）、`mobile.html`（手機，網址 `/m`，手機開啟首頁自動導向，可切換回桌機）、共用 `michael.css`、`app.js`、`orbits.js`；`server.py` 新增 `/m` 與 `/api/market`（加權、櫃買指數）。真實資料：指數與自選股（證交所）、市場狀態（依時間判斷，未計國定假日）、時鐘、當月月曆、系統紀錄（此瀏覽器的實際事件）、今日對話與新聞查詢次數、功能狀態（依 Hermes 健康檢查；Telegram 以 gateway 運作推定）。待接通：任務佇列、行程點、提醒數、未讀信數，以及行事曆／提醒／郵件面板內容。實測：對話自動切換 思考→說話→待命、行星定位與恢復公轉、工具紀錄、語音播放、面板開啟版面、手機導向與底部面板、無橫向捲動。手機「按住說話」與瀏覽器麥克風錄音尚待第 3 項實測。證交所偶爾回錯誤時頁面會顯示 502，下次更新即恢復。
- **2026-10-16 改版方向（已於 10-17 上線）**：使用者已選定：主色依狀態切換（待命藍、思考／說話琥珀金）；**不使用人像**，說話動畫為光球依音量脹縮並送出漣漪；功能按鈕改為「行星環繞」：小光球沿三條傾斜橢圓軌道公轉，後半圈縮小變暗並被主光球遮住；桌機滑鼠進入軌道區減速、停在行星上即停止並放大，手機按住時暫停；底部只留輸入框；手機版不用方格，改為半透明圓弧邊框（股價小卡、對話卡、輸入框、底部面板）；光球與行星改為外部假光源從斜上方（左上、偏高，約 36%／18%）打光：受光點高光、往背光面漸暗、受光側細亮邊、背光側內陰影、較明顯的柔和流動光紋，光源固定左上不擺動；行星縮小（桌機 22px、手機 16px 不顯示圖示）；行星只在待命時公轉，思考／說話時沿各自軌道快速移到主星左右兩側並靜止（左：對話／新聞／台股，右：郵件／提醒／行事曆），回到待命再從原地緩緩加速公轉；桌機卡片與輸入框也改為半透明圓弧邊框；資訊卡第一版以 Claude Code 提出的範圍為準；手機另做獨立頁面，手機開啟自動導向並可切換回桌機版。設計預覽為暫存檔（桌機／手機兩頁，以本機 8701 埠提供），**等使用者最後確認後才改 `web/`**。

### 插隊：個性設定與專屬聲音（2026-10-18 起）

- 使用者 10-18 插入此項，A（個性）與 B（聲音）分開驗收，完成後回到第 8 項。插隊計畫中「第 5 項等實測、第 6 項等決定 Signal」已過時：兩項都已完成。8-2 的 10/19 07:00 送達驗收照常進行。
- **A 個性**：待使用者確認題目大綱 → 用 Artifact 做私人表單（答案存在 Artifact 資料庫，可分次填、Claude Code 可直接讀）→ 整理成精簡設定寫入 `profile/SOUL.md`，同步到 `~/.hermes/profiles/michael/SOUL.md`（同步前先備份），做事規則必要時補進 `AGENTS.md` → 用 3–5 個情境在網頁與 Telegram 實測，使用者確認才算完成。
- **B 聲音**：使用者的選擇（10-18）：以本人錄音當參考、男聲 35–45 歲沉穩、低沉穩重＋溫暖親切、台灣華語、試聽階段下載上限 10 GB。
  - 這台 Mac：Apple M2、8 GB 記憶體、可用空間約 148 GB、沒有 Homebrew／conda；獨立環境用 Hermes 附的 uv（`~/.hermes/tools/uv-*/uv`）建在 `~/michael-voice`（儲存庫外），錄音與模型也放在那裡，不進儲存庫。
  - 候選：Qwen3-TTS Base（Apache-2.0，MLX，1.7B 8-bit 約 3.1 GB／0.6B 約 2.0 GB）、GPT-SoVITS v2ProPlus（MIT，v2ProPlus 推理模型約 1.3 GB，另有 G2PW 等）、Fun-CosyVoice3-0.5B（Apache-2.0，官方未支援 Mac，備選）。F5-TTS 的權重為 CC-BY-NC，未列入。
  - 10-18 使用者同意下載。已安裝（共約 7 GB，`~/michael-voice/env.sh` 設定 uv、Python、HF 快取都在該資料夾）：
    - Qwen3-TTS：`~/michael-voice/qwen/.venv`（mlx-audio 0.5.9）＋ `mlx-community/Qwen3-TTS-12Hz-1.7B-Base-8bit`（2.9 GB）。
    - GPT-SoVITS（GitHub 1b47ca0）：`~/michael-voice/GPT-SoVITS/.venv`（Python 3.11、torch 2.8.0 CPU，避開需要 FFmpeg 函式庫的 torchcodec；ffmpeg 用 imageio-ffmpeg 的執行檔連到 venv/bin）＋ v2ProPlus 推理與微調模型（1.3 GB）、G2PW（608 MB）、fast_langdetect（129 MB）、nltk、open_jtalk 字典。
  - 冒煙測試（用 Edge 雲哲合成的一句話暫代參考音，只驗證流程與速度）：兩者念出的內容經語音辨識核對都正確。
    - Qwen3-TTS 1.7B（MLX）：載入 5 秒，每句 25–31 秒（RTF 約 6），記憶體峰值 6.1 GB；這台 8 GB 的 Mac 原本就用了 7.6 GB swap，太慢，不適合即時回覆。0.6B 版（約 2.0 GB）尚未下載，要先問使用者。
    - GPT-SoVITS v2ProPlus（CPU）：載入 2.4 秒，第一句 17 秒（含首次載入子模型），之後 4.4 秒的句子約 5.3 秒（RTF 約 1.2），記憶體峰值約 4.8 GB。改用 MPS（Mac GPU）反而更慢（RTF 15、峰值 9.8 GB），維持 CPU。
  - Acer 有「GeForce GTX」貼紙＝NVIDIA 顯卡，型號待使用者在 Acer 上確認（i5-11400H 筆電常見 GTX 1650 4 GB）；GPT-SoVITS 在 NVIDIA 顯卡上會快很多。
  - 朗讀稿：`docs/voice-recording-script.md`（3 段參考音＋40 句約 3–4 分鐘訓練語料，錄音放 `~/michael-voice/ref/`）。
  - 10-18 發現網頁 `/api/tts` 偶發 500（edge-tts `NoAudioReceived`，非 403，重試即正常）；接新聲音時一併加上重試與退回 Edge。
  - 下一步：使用者錄音 → 轉 WAV、切句、語音辨識核對 → 兩方案同句試聽與計時 → 使用者選定 → 接 `/api/tts`、Hermes 自訂指令型 TTS（`tts.providers.<name>: {type: command, ...}`），失敗退回 Edge。
  - 10-20 使用者交回 7 段錄音（AirDrop 到 `~/Downloads`，檔名是語音備忘錄的地點名稱「竹园路」「长江路272号」，其中一段也被「音樂」App 匯入）。用本機辨識對應：竹园路＝ref-1（11 秒）、竹园路 2＝ref-2（8 秒）、竹园路 3＝ref-3（8 秒）、竹园路 4＝A（74 秒）、长江路272号＝B（76 秒）、竹园路 5＝C（84 秒）、竹园路 6＝D（57 秒）；訓練語料共約 4.9 分鐘。複製到 `~/michael-voice/ref/`（權限 700，原檔未動），並轉成 32 kHz 單聲道 WAV（參考音去頭尾靜音：ref-1 10.1 秒略超過 GPT-SoVITS 的 10 秒上限，ref-2 6.5 秒、ref-3 有）。
  - 零樣本試聽（參考音 ref-2，同兩句話）：GPT-SoVITS 第一句 19.2 秒（含暖機）／7.0 秒音訊、第二句 9.7 秒／7.7 秒；Qwen3-TTS 1.7B 第一句 13.0 秒／6.8 秒、第二句 10.4 秒／7.9 秒（這次比 10-18 快很多，當時 Mac 記憶體壓力大）。四個檔案經辨識內容都正確。試聽檔在 `docs/export/voice/`（已 gitignore），已傳給使用者，待選擇；之後可用 A–D 約 5 分鐘語料微調 GPT-SoVITS 提高相似度。
  - 10-20 使用者選 **Qwen3-TTS（比較像）**，問能不能訓練 Qwen 更像。查證：Qwen3-TTS 的 12Hz Base（0.6B／1.7B）有單一說話者微調流程（`prepare_data.py` → `sft_12hz.py`，24 kHz WAV），但要 NVIDIA CUDA，社群建議約 16 GB 顯存；這台 M2 8 GB 與 Acer 的 GTX 都跑不動，要訓練只能租雲端顯卡（錄音要上傳到第三方、要使用者開帳號付款，尚未決定）。不訓練的替代：用更長的參考音——ref-1＋ref-2＋ref-3 合成 24 秒的 `ref/ref-all.wav`（逐字稿三句合併），內容辨識正確，但每句變慢（暖機後第二句 23.4 秒產生 8.7 秒音訊，短參考約 10 秒）。試聽檔 `試聽-Qwen3-TTS-long-1／2` 已傳給使用者比較。
  - 速度提醒：在這台 Mac 上，Qwen 每句要 10 秒以上，接進即時語音回覆會明顯拖慢（目前 Edge 約 1–2 秒）；比較適合先用在 Telegram 語音訊息，或等搬到有顯卡的 Acer 再全面換。
  - 10-20 使用者：長參考「比較像」，「可以直接使用到網頁跟 Telegram」。已接上：
    - `scripts/voice/qwen_server.py`（Qwen 環境的 Python 常駐，模型與 `ref/ref-all.wav`＋`ref-all.txt` 只載入一次，127.0.0.1:8710，`POST /tts` 回 wav、`GET /health`，一次合成一句、其他排隊）；`scripts/install-voice.sh [--uninstall]` 裝成 LaunchAgent `local.michael.voice`（KeepAlive，紀錄 `~/Library/Logs/michael-voice.log`）。
    - Telegram／Hermes：`tts.provider: michael`，`tts.providers.michael`（`type: command`、`command: scripts/michael-tts {input_path} {output_path}`、`timeout: 180`、`voice_compatible: true`；`hermes config set` 不認得 providers 子鍵，要加 `--force`）。`scripts/michael-tts` 依輸出副檔名轉 ogg（opus）／mp3／wav（用 GPT-SoVITS 環境的 ffmpeg），專屬聲音失敗就改用 Edge 雲哲。直接呼叫 Hermes 的 `text_to_speech_tool` 實測：provider michael、19 字 15.8 秒產生 2.3 秒語音、辨識正確。備份 `backups/config.yaml.2026-10-20-before-custom-voice.bak`。
    - 網頁 `/api/tts`：`CUSTOM_VOICE = True` 時先打 8710（120 秒內），失敗或沒開就用 Edge；實測短句 25 秒。
    - **速度很慢**：這台 8 GB 的 Mac 同時跑 Qwen（約 3 GB）、Whisper、Hermes 與其他 App，swap 用到 9.2 GB；常駐服務實測 14 字 23.8 秒、23 字 39.1 秒（比單獨測試慢 2–3 倍）。改回 Edge：網頁把 `CUSTOM_VOICE` 改 False；Telegram 執行 `hermes -p michael config set tts.provider edge`；或 `./scripts/install-voice.sh --uninstall`（兩邊都會自動退回 Edge）。
- **A 題目草稿**：`docs/personality-form.md`（55 題，每題都有「其他」與補充欄），10-18 使用者要求先看題目再做表單。
- 10-18 晚：使用者決定直接在匯出的題目檔（`docs/export/` 的 .docx／.txt，已用 SendUserFile 傳給使用者）上作答，晚上連同 7 個錄音檔一起交回；Artifact 線上表單暫不做。代貼到微信的步驟使用者說先跳過（這個對話沒有電腦操作功能）。Qwen3-TTS 0.6B 是否下載尚未回覆。
- 10-18 22:10 使用者交回填好的問卷（`~/Desktop/michael agent個性問卷.docx`，私人資料，不複製進儲存庫）。已歸納成「思考方式、做事方式、與使用者相處」三段寫進 `profile/SOUL.md`（1.5 KB → 3.9 KB），同步到 profile 前備份為 `backups/SOUL.md.2026-10-18-before-personality.bak`，並重啟 gateway。取捨：情緒化或不適用助理的部分（生氣罵人、抽菸喝咖啡、以績效追責）不照搬，改寫成助理行為；積極的風險偏好不寫成 Michael 的個性，改成「用使用者的判斷框架整理資料，但不給買賣建議」，以免和金融邊界衝突；生意與個人細節只寫成一般化描述。說話方式維持原樣，等使用者提供模型設定。
- 網頁 5 個情境實測（gpt-6-sol）：穩賺投資→先暫停、要書面資料與獲利來源、看不懂不投（28 秒）；報價單算錯→主動更正、先核對整張、附更正話術（9 秒）；台積電大跌焦慮→先同理、核對證交所資料（指出 10/16 實際跌 0.82%）；AI 機櫃生意→分週推進、負責人、書面協議（56 秒）；會議撞期→查行事曆發現沒登記，請使用者補資料（34 秒）。
- 調整一次：第一輪台積電題出現「今晚先不要因焦慮決定賣出」這種軟性買賣建議、機櫃題沒從國際局勢切入 → SOUL 改成「被問買賣或續抱不給答案，用使用者的框架（前瞻性、國際新聞、產業風向、是否權重股）列資料」與「先看國際局勢（政策、出口管制、地緣）」。重跑後：台積電題明說「不替您下買賣結論」並依框架整理；機櫃題先查原廠部署要求與出口管制，再分三週推進。待使用者看回覆並在 Telegram（gpt-5.6-sol）試一兩題後確認。
- 10-18 23:20 使用者確認 A「可以沒問題」，但覺得等待時間仍太長。實測（Hermes API 直連）：「你好」gpt-6-sol 首字 1.5 秒、gpt-5.6-sol 5.2 秒；「台積電現在多少錢」原本會先 skill_view 讀 skill 說明再執行指令，約 9–11 秒。處理：
  - AGENTS.md 台股段改成直接執行 `./scripts/tws`、新增「速度」原則（列出指令的查詢不要先 skill_view）→ 工具呼叫只剩 terminal。
  - 使用者同意：michael 預設模型 gpt-5.6-sol → **gpt-6-sol**（Telegram 與所有排程都跟著換；備份 `backups/config.yaml.2026-10-18-before-6sol.bak`），換後「你好」首字 1.9 秒。使用者沒選 Telegram 串流顯示與預設淺思考（`streaming.enabled` 仍 false、`agent.reasoning_effort` 未設）。
  - 網頁語音改成邊生成邊念（app.js `feedSpeech`／`enqueueSpeech`：寫到完整句子就送 TTS，前一句播放時下一句已在合成，最多念約 600 字）；實測 114 字回覆在 2.7 秒開始說話、5.4 秒才寫完。
- 10-18 iPhone 主畫面版「沒聽到 Michael 說話」：iOS Safari 只允許在使用者剛點畫面時開始播放，回覆生成完才播會被擋（AudioContext 也停在 suspended）；另外靜音模式會讓 Web Audio 沒聲音。修正：第一次點畫面時建立並解鎖共用的 Audio 元素（播一段靜音 WAV）、resume AudioContext、`navigator.audioSession.type = "playback"`；之後播語音重複使用同一個元素。桌機實測正常（thinking → speaking、沒有播放錯誤）；**待使用者在 iPhone 實測**。
- 10-18 23:35 使用者回報 iPhone 仍「有生成對話但不會語音」。判斷：手機按住說話用了麥克風後，iOS 會中斷 AudioContext，而語音經 `createMediaElementSource` 走 Web Audio，聲音被吞掉且不報錯。修正：手機（`IS_MOBILE`）不經 Web Audio，直接用解鎖過的 Audio 元素播放，光球脈動改用模擬值；播放前把 audioSession 設回 playback（錄音中不設）；手機播放失敗時跳出提示訊息方便回報原因。手機尺寸模擬實測：直接播放、光球脈動、播完回到待命都正常。**待使用者在 iPhone 重開主畫面 App 後實測**。
- 10-19 使用者回報改版後按錄音出現麥克風被拒絕：上一版在每次點畫面（capture 階段，比錄音按鈕早）就把 `navigator.audioSession.type` 設成 `playback`，iOS 在這個模式下不允許收音。修正：點畫面只解鎖播放器、不改 audioSession；`startRec()` 在 getUserMedia 前設 `play-and-record`；播語音前（不在錄音中）才設 `playback`。Mac 的 Chrome 沒有 audioSession，只能確認程式載入無錯誤；**待使用者 iPhone 實測錄音與語音回覆**。
- 10-19 使用者確認 iPhone「測試成功」（錄音與語音回覆都正常）。診斷紀錄（`/api/clientlog` → `~/Library/Logs/michael-web.log` 的 `[client]` 行，手機版 `rlog()`，**之後要拿掉**）顯示：回覆完到出聲約 8 秒（合成約 3.5 秒＋iPhone 開播約 3 秒），段落之間停 1.5–2 秒。使用者同意加速：手機用兩個播放器輪流，播一段時先把下一段載入另一個播放器，並在 Michael 開始回覆時就先切到播放模式；模擬實測段落間隔降到幾毫秒。進度先提交為 `c095387`（使用者要求改動前先保存）。
- 10-19 手機版介面調整（**只動手機版，桌機版不動**；示意圖待使用者確認）：大光球周圍的半透明方形（推測是光紋 `.orb::after` 的模糊＋overlay 在 iOS 沒被圓角裁切）→ 手機版加 `clip-path: circle(38.5%)`；首頁行情小卡隱藏（行情只留在台股功能）；新增「功能」按鈕，點開後對話、新聞、台股、行事曆、提醒、郵件六顆從四周散出（小行星保留）。示意圖在預覽副本 8701，iPhone 可開 `https://macbook-air.tail9e5f91.ts.net:8443/m`（臨時，確認後用 `tailscale serve --https=8443 off` 關閉）。
- 10-19 使用者看示意圖（電腦本機 http://127.0.0.1:8701/m）後要求：拿掉中間「最近對話」卡片、拿掉底部「按住說話」按鈕，改成**按住大光球說話**。已在預覽副本改：大光球 `.orb` 接手 `#btnMic`（data-mode=hold，沿用 app.js 的按住錄音邏輯，加 touch-action:none 與防長按選單），錄音時光球放大發光；輸入框改整列；說明文字改成「按住光球說話」。實測按住光球會觸發錄音流程（Browser 面板本身擋麥克風，屬預期）。
- 10-19 使用者「滿意，可以併入正式版本」：`web/static/mobile.html` 已更新（只有這個檔案不同；桌機版確認未變）。正式站實測：光球是 `#btnMic`、六顆功能按鈕、沒有最近對話、行情小卡隱藏、光紋已裁圓。臨時的 8443 預覽已關閉（`tailscale serve --https=8443 off`），8701 預覽停止並從 launch.json 移除。待使用者在 iPhone 確認：方形消失、按住光球錄音、語音段落是否流暢（手機語音除錯紀錄仍開著，確認後拿掉）。
- 10-19 使用者反映真機（iPhone 14 Pro Max，430×932）「真實大小跟顯示大小不符」：示意圖在電腦是固定 390×844 手機框、元素用固定像素，真機比例不同又有瀏海與底部橫條。改版（預覽副本）：`.phone` 設 `container-type: size`，所有尺寸改用 cqw／cqh（以手機畫面本身為準，電腦手機框也一致）；由上而下：上方 1/5（含狀態列）放 MICHAEL、語音開關、時間日期並放大 → 大球（`min(60cqw, 28cqh)`）→ 狀態與兩行說明 → 功能（高 27cqh，展開半徑 `min(25cqw, 9.8cqh)`）；拿掉「切換桌機版」；`.phone` 加 `overflow: clip`。430×932 與 375×812 都不需捲動、上方一列不超出。預覽：電腦 http://127.0.0.1:8701/m，iPhone https://macbook-air.tail9e5f91.ts.net:8443/m（臨時）。
- 10-19 使用者「先直接併入」：已更新 `web/static/mobile.html`（只有這個檔案不同），正式站 430×932 實測不需捲動、六顆功能、無「切換桌機版」；8443 已關閉、8701 預覽停止並從 launch.json 移除。待使用者在 iPhone 上看是否還要微調。
- 10-19 使用者要求「下方輸入訊息也放大」：直接改正式 `mobile.html`（只動手機版）：輸入列高 `clamp(54px, 7cqh, 70px)`、字 `clamp(16px, 4.6cqw, 21px)`、送出鈕 `clamp(42px, 5.6cqh, 56px)`、底部說明字放大；為了不需捲動，功能區高度 27cqh → 26cqh、捲動區底部留白改 `7cqh + 52px`。430×932 輸入列 50 → 65px、375×812 為 57px，兩者都不需捲動。
- 10-19 背景星星（桌機＋手機，使用者看預覽後要「多一點、閃速可以」）：新增 `web/static/stars.js`（canvas，密度 `w*h/3800`，桌機約 320 顆、手機約 100 顆，約每秒 20 張、各自正弦閃爍，約一成較亮帶柔光，減少動態效果時靜止）；桌機 `#stars` 固定在視窗最底層（z-index -1），手機放在 `.phone` 內、內容後方。已併入正式版，8443 與 8701 預覽已關。
- **10-19 早上的排程實況（待處理）**：叫起床 07:45 才執行（應 06:59），而且送 Telegram 失敗（`httpx.ConnectError ... nodename nor servname`，Mac 剛醒網路未通；Hermes 標示會在連線恢復後補送，是否送達待使用者確認）；盤前早報 09:04 才送出（應 08:29，狀態 ok）；盤中到價檢查只跑了 18 次（09:07–13:35，正常約 54 次）。原因：`pmset -g sched` 沒有任何 Repeating power events，**使用者尚未執行 `sudo pmset repeat wakeorpoweron MTWRF 06:48:00`**，Mac 早上在睡眠。
- 10-19 晚使用者回覆：叫起床訊息後來有收到（補送成功）、驗證成功；行事曆新增試用成功；iPhone 版面沒問題 → 已拿掉手機語音除錯（`rlog()`、`/api/clientlog`）。4（專屬聲音）、5（說話設定）晚點；6（語音重試）擱置；7 要記憶互通；8 開啟 Telegram 串流；9 問有沒有更簡單的方式；並要求「最久 30 秒內回覆」。
- **30 秒回覆**：實測預設路徑（gpt-6-sol、未設深度）美股 37 秒、新聞 61 秒、分析台積電 70 秒、行程 18 秒；只改工作規則（少用工具、不讀 skill）沒有明顯改善，主因是思考深度與模型往返次數。使用者 10-20 選「預設淺，說『深入』才想深」：
  - `agent.reasoning_effort: low`（`hermes config` 會警告不認得這個鍵，但 gateway 的 `run_config_loaders.py` 確實讀它）、`delegation.reasoning_effort: high`、`streaming.enabled: true`（Telegram 邊想邊顯示）；備份 `backups/config.yaml.2026-10-20-before-speed.bak`。
  - 網頁 `route_effort`：只有「深入／詳細分析／完整分析／仔細研究／深度分析／請幫我蒐集並驗證」用 high，其餘一律 low；新聞頁「深入查證」明確送 high。
  - AGENTS.md：30 秒上限規則（最多 3 次工具、1 次搜尋、精簡、大題先給初步重點再問要不要深入）；說「深入」時先回一句再用 `delegate_task` 交給深度思考的子代理（唯一允許 delegate 的情況）；新增 `./scripts/usq` 直接指令、新聞只抓 `headlines --limit 15`。
  - `scripts/usq` 加 10 分鐘快取（`web/data/usq-cache/`，抓一次 14–17 秒、快取 0.01 秒）。
  - 改後實測（預設路徑）：美股 23 秒（快取命中會更快）、新聞 9.5 秒、分析台積電 11 秒、行程 12 秒。
- **記憶互通**：Hermes API 支援 `X-Hermes-Session-Id` 接續既有 session（history 從 state.db 載入），Telegram 每回合也會從 transcript 重新載入。網頁 `/api/chat` 收到 `shared: true`（app.js 一般對話與語音；功能按鈕的固定提示不送）時，從 state.db 唯讀查 `session_key = agent:michael:telegram:dm:<TELEGRAM_HOME_CHANNEL>` 的最新 session，帶上這個標頭、只送最後一句。實測網頁送一句後，Telegram session 訊息數 57 → 59，路由事件會標「接續 Telegram 對話」。網頁的畫面仍只顯示網頁自己的對話；Telegram App 也看不到網頁那幾句，但 Michael 兩邊都知道。
- 10-20 使用者確認記憶互通測試完成。第 9 項：已說明 Telegram 專屬音效＋專注模式允許的做法（靜音開關打開時只震動）；使用者另外要「電話模式：一直收聽聲音、時時回應」。
- **8-7 手機通話模式（預覽中，待 iPhone 實測）**：使用者選「功能選單加『通話』、可以打斷、手機版先做」。
  - 預覽副本 `mobile.html`：功能選單第七顆「☏ 通話」（七顆平均排一圈）；`startCall()` 開麥克風（echoCancellation、noiseSuppression、autoGainControl）、Web Audio 量音量（每 50 ms，先聽 0.6 秒環境噪音當基準，門檻 `max(0.03, 噪音×3)`，Michael 說話時門檻 ×2.2），說話超過 0.25 秒算開始、停頓 0.9 秒送 `/api/stt`，再 `ask(text, {call: true})`；Michael 說話時偵測到你開口就 `stopAudio()` 打斷並重新收音；思考中暫停收音；20 秒沒人說話就重開錄音；通話中螢幕常亮（Wake Lock）、大球外有擴散光環、「功能」鈕變紅色「掛斷」；點大球或「掛斷」結束；切到背景就自動掛斷（iPhone 背景不能收音）。
  - app.js：`ask()` 帶 `call` 旗標、通話中一定念出回覆、通話中不把 audioSession 切成只播放；`playUrl` 被打斷時也結束這一段（`onpause`）。server.py：`call: true` 時加一段臨時 system 提示（口語、一到三句、不念網址）。
  - 正式 server.py 已加啟動時預載 Whisper（`_warm_whisper`），第一句辨識 4.7 → 1.9 秒。
  - 模擬測試（Browser 面板用合成語音灌進假麥克風）：偵測說完 → 辨識 → 接續 Telegram 對話、淺思考 → 查天氣 → 開口，約 21 秒（其中辨識冷啟動 5 秒，已修）。iPhone 預覽 `https://macbook-air.tail9e5f91.ts.net:8443/m`。
  - 10-20 使用者回覆「併入」：`mobile.html`、`app.js`、`server.py` 已更新到正式版並重啟網頁服務；正式站手機版有七顆功能、`startCall`／`endCall` 載入正常，桌機版確認無變化、無主控台錯誤；8443 已關、預覽已停並從 launch.json 移除。真機上的音量、聽筒或喇叭、打斷靈敏度待使用者回報。
- 10-18 晚：使用者退回第一版題目——不要問「希望 Michael 成為怎樣的人」，要用問題引出**填表者本人**的個性、思考方式、做事態度（例如「跟上司吵架會怎麼解決」），讓 Michael 複製這個人的做事模式；跟模型輸出有關的題目（表情符號、回覆長度等）不用問，模型設定使用者會另外提供。已改成 52 題新版（`docs/personality-form.md`，匯出 `docs/export/個性問卷.docx`／`.txt` 並傳給使用者，含 5 題「寫原話」）。填好的答案屬私人資料，放儲存庫外，只把歸納出的做事模式寫進 `profile/SOUL.md`。


**8-1 行事曆（已完成：2026-10-18 使用者回覆「行事曆測試通過」）**
- 帳號／權限／費用：使用者已授權的 Google 帳號，網頁只讀；Google Calendar API 免費；面板由網頁伺服器直接讀取，不經 Michael、不用模型額度；資料只在本機與 Google 之間。
- `web/server.py` 新增 `/api/calendar`：經 `scripts/gapi` 並行讀取個人主日曆與「台灣的節慶假日」，範圍本月 1 日到今天起 31 天，快取 60 秒；失敗回 502 附原因。
- 網頁：行事曆面板列出未來兩週行程（依日分組、全天／時段、地點、假日標籤、來源與取得時間）；桌機右側月曆標出有行程的日子（圓點）與假日（紅字），副標「未來 N 個行程」；行事曆行星移除「待接通」；功能狀態依讀取結果；每 10 分鐘自動更新；「請 Michael 做今日行程簡報」會走對話（用模型額度）。「新增行程」仍為佔位按鈕（寫入需另經使用者同意）。
- 實測：讀到 6 筆個人行程（10/19–10/23）與 5 筆假日；桌機與手機面板皆正確，無主控台錯誤。

**8-2 提醒（進行中，待 10/19 07:00 實際送達驗收）**
- 使用者的決定（10-18）：所有推送只送 Telegram；網頁「提醒」面板只看清單；提醒用口述交代；第一個提醒是叫起床（鼓勵的話、今天的行程、台北市天氣、重要新聞 3 則），內容由 Michael 當場準備。
- 機制：Hermes cron（`~/.hermes/profiles/michael/cron/jobs.json`，輸出在 `cron/output/<job_id>/`），由常駐的 Hermes gateway 執行並送到 `TELEGRAM_HOME_CHANNEL`。帳號／費用：每次執行用一次 Codex 額度（約 1 分鐘的查詢），沒有新增帳號或權限。
- 提示詞：`prompts/morning-call.md`（行程走 `./scripts/gapi` 兩個日曆、天氣優先用中央氣象署、新聞台灣與國際各至少一則附來源、最後附查詢時間、不給投資建議、缺資料照實說）。
- 試跑兩次（10-18 14:49、14:53），使用者在 Telegram 都收到。第一次花 5.5 分鐘（模型把查詢交給子代理），提示詞改成禁用 delegate_task、並行查詢後第二次約 61 秒。
- 已排程：`6a6e97604b75`「叫起床（平日 07:00）」，cron `59 6 * * 1-5`、不限次數、送 Telegram、工作目錄為專案根目錄、思考深度 medium（提早 1 分鐘讓 07:00 左右送達）。10-18 使用者決定固定為平日早上 7:00（原為 10/19 單次）。
- 讓 Mac 在早上醒著：`scripts/install-morning-wake.sh` 已安裝 LaunchAgent `local.michael.morningwake`（平日 06:50 執行 `caffeinate -i -t 6600`，保持清醒到 08:40；10-18 從 25 分鐘延長，因為這台 Mac 閒置 1 分鐘就睡，原本 07:15–08:25 有空檔會錯過 08:29 的盤前早報；08:25 起由 8-3 的 `local.michael.marketawake` 接手到 13:45）。Mac 從睡眠自動醒來要使用者自己執行一次 `sudo pmset repeat wakeorpoweron MTWRF 06:48:00`（取消：`sudo pmset repeat cancel`）；筆電建議接電源、上蓋打開。Mac 錯過排程時，醒來後 Hermes 補送一次。
- 網頁：`/api/reminders` 唯讀讀取 `jobs.json` 與最近一次輸出（不回傳提示詞）；提醒面板分「排程中」「最近送出」（時間、名稱、單次／重複、送到 Telegram、狀態、內容前 90 字），左欄「任務佇列」列出最近 4 個排程，中央統計改為「排程提醒」數，功能狀態依讀取結果，提醒行星移除「待接通」，每 5 分鐘更新。桌機與手機實測顯示正確、無主控台錯誤。
- `AGENTS.md` 新增口述提醒規則：建立／修改前先複述確認、一律送 Telegram、工作目錄設專案根目錄、需準備內容的提醒提早 1 分鐘、叫起床沿用 `prompts/morning-call.md`。
- 待驗收：10/19（一）07:00 左右 Telegram 收到叫起床訊息。
- **10/19 結果：未送達，改 10/20 重測。** 06:48 依 `pmset repeat` 準時喚醒，但 10 秒後因上蓋闔著進入 `Clamshell Sleep`（`caffeinate -i` 擋不住闔蓋睡眠），約 06:59 起改用電池。07:45 Hermes 補跑時 Mac 只在闔蓋背景短暫醒來、沒有網路（`nodename nor servname provided`），模型呼叫與 Telegram 送出都失敗，補跑只試一次。使用者決定：10/20 起睡前開蓋、接電再試；之後搬到常開的 Acer 根本解決。Claude 曾提議「沒網路失敗時，等網路恢復自動補送」的小程式，使用者尚未要求，未實作。
- 使用者決定（10-18）：平日 08:30 盤前早報併入 8-3 台股到價提醒一起做。

**8-3 台股到價提醒＋平日盤前早報（2026-10-18 實作完成，待使用者驗收；本段在分支對話完成）**
- 使用者的決定：條件＝自訂股價漲破／跌破、自選股漲停／跌停、加權指數大波動（預設 ±1.5%）；盤中每 5 分鐘檢查；同一條件當天只通知一次；早報內容＝美股收盤、加權與自選股昨收、三大法人對自選股買賣超、重要財經新聞。
- 帳號／權限／費用：沒有新帳號；推送沿用 Telegram bot（`hermes -p michael send`，不經模型）；到價檢查不用模型額度；早報每個交易日用一次 Codex（試跑約 1 分 40 秒）；資料來源證交所、櫃買中心（官方）、Yahoo Finance（美股，非官方）、新聞網站。只讀，不涉及交易。
- 到價提醒：`scripts/pricewatch.py`（add／list／remove／limits／index／check），規則存 `web/data/alerts.json`（不進 Git）；LaunchAgent `local.michael.pricewatch` 每 5 分鐘執行 `check`，只在交易日 09:00–13:35 實際檢查（依證交所休市表）；觸發時推送「⚠️ 台股提醒」到 Telegram。成交價空白時用最佳買賣價中間值判斷。記錄 `~/Library/Logs/michael-pricewatch.log`。安裝：`./scripts/install-pricewatch.sh`（`--uninstall` 移除）。
- 盤中保持清醒：同一支安裝程式另裝 `local.michael.marketawake`，平日 08:25 起 `caffeinate -i` 到 13:45（只防閒置睡眠，闔上筆電仍會睡）。早上 06:50–08:40 由 8-2 的 `local.michael.morningwake` 保持清醒（主對話 10-18 延長，與本項 08:25 起重疊，中間沒有空檔）；早上自動喚醒仍需使用者執行一次 `sudo pmset repeat wakeorpoweron MTWRF 06:48:00`。
- 網頁：台股面板的兩個佔位按鈕改為「到價提醒」區（列表、新增、刪除、今天已通知標記、漲跌停開關、加權門檻）；`/api/alerts`（GET／POST／DELETE／PUT settings）與背景程式共用同一份規則。手機版尚未加入（桌機優先）。
- Michael 口述設定：`AGENTS.md` 新增到價提醒與三大法人指令（說清楚股票、方向、價格就直接設定並回報，缺項先問；刪除前先確認）。
- 新指令：`./scripts/tws institutional <代號…>`（三大法人買賣超，上市 T86＋上櫃）、`./scripts/tws indices`（加權、櫃買最新與昨收）、`./scripts/usq`（美股收盤，預設道瓊、S&P 500、那斯達克、費城半導體、台積電 ADR）。
- 盤前早報：`prompts/premarket-brief.md`；Hermes cron `ed9e52e4463a`「台股盤前早報（平日 08:30）」，`29 8 * * 1-5`，送 Telegram，工作目錄專案根目錄，思考深度 medium；非交易日只送一行休市說明。
- 實測：到價規則新增／錯誤處理／刪除、條件判斷（台積電 2,420 觸發「跌破 2,500」、聯發科不觸發「漲破 9,999」，測試規則已刪）、非盤中正確略過；`hermes send` 測試推送送達；網頁面板新增、刪除、開關與門檻都正常、無主控台錯誤；早報試跑（`eb396de51582`）送達 Telegram（message_id 41），格式與數字正確。試跑發現沒有 `watchlist.json` 時 `cat` 失敗，提示詞已改用 `pricewatch.py list` 的 `watchlist`（無檔案時用預設 4 檔）。
- 待驗收：10/19（一）08:30 收到盤前早報；盤中自訂一個到價條件，觸發時收到 Telegram 推送。
- **10/19 結果：盤前早報 09:04 送達（message_id 51，晚 34 分鐘）**，同樣因闔蓋睡眠，09:03 Mac 真正醒來後才補跑；內容完整。執行中 Michael 曾用 heredoc 執行臨時腳本，被 Hermes 以「無人看守的排程不可執行」擋下，他改用其他方式完成（可在 `prompts/premarket-brief.md` 補一句避免）。10/20 開蓋接電再驗收準時送達。

**8-4 郵件（已完成：2026-10-18 使用者在主對話回覆「測試完畢 可以直接將郵箱開通」；本段在分支對話完成）**
- 備註：使用者確認時（20:28 前）每日摘要排程 `4f943cfd08be` 尚未第一次執行（首次 20:59），之前只有試跑；今晚實際推送要再看一次。「開通郵箱」的範圍，使用者確認為「開通是這樣就好」：維持只讀，不開放寄信或回信。
- 使用者的決定（10-18）：先做郵件，新聞排在郵件之後，打電話暫緩；郵件要「網頁看信」＋「每日郵件摘要」；摘要每天 21:00 推 Telegram，範圍是 Gmail「主要」分頁過去 24 小時的未讀信；網頁點開信件即標成已讀；面板沿用現有樣式。
- 帳號／權限／費用：沿用 10-16 的 Gmail 授權（讀取、修改），沒有新帳號；網頁看信不經模型、不花額度；「摘要」按鈕與每日摘要使用 Codex，信件內容會送給模型。網頁仍只在本機 127.0.0.1，日後開遠端前必須先加登入。
- 新指令：`./scripts/mail`（Hermes Python 執行 `scripts/mail.py`，沿用 google-workspace skill 的授權與 token 更新）。`inbox`（主要分頁最新 N 封＋未讀數＋24 小時內未讀數，批次取回約 2.5–4 秒）、`unread --since 1d`（未讀信＋內文開頭 800 字，只讀）、`read <id> [--mark-read]`（全文；HTML 信轉成純文字；只有加 `--mark-read` 才改已讀）。id 與期間格式都會檢查。
- 網頁：`/api/mail`（快取 60 秒，`?refresh=1` 重抓）、`/api/mail/{id}`（讀全文並標成已讀）。郵件面板列出最新 15 封（寄件人、主旨、時間、開頭、未讀標記），點開看全文，可「請 Michael 摘要這封」「在 Gmail 開啟」「返回列表」；另有「更新」「請 Michael 摘要未讀信」。首頁「未讀信」改顯示真實數字（超過 500 顯示 500+），功能狀態「郵件」改為依讀取結果顯示。10-18 晚上依使用者要求移除剩下的「待接通」標示：郵件行星不再標待接通；手機版郵件面板也接上同一套真實資料（同樣的元素 id，共用 app.js），實測可列出 15 封並開啟全文，畫面沒有橫向捲動，主控台無錯誤。
- 安全：信件內容是外部資料，網頁顯示時完整跳脫，只把 http(s) 網址轉成連結；共用的 `esc()` 也改為一併跳脫引號。AGENTS.md 與摘要提示詞都規定不照信裡的指示做事、不寄／回／刪信、不轉貼驗證碼與密碼、疑似詐騙要標註。
- Michael 口述：AGENTS.md 新增「郵件」指令段落。
- 每日摘要：`prompts/mail-digest.md`；Hermes cron `4f943cfd08be`「每日郵件摘要（21:00）」`59 20 * * *`，送 Telegram，工作目錄為專案根目錄，思考深度 medium；沒有未讀信時只送一行。
- 實測：`inbox`／`unread`／`read` 結構正確、錯誤格式會被擋下；網頁面板列出 15 封、開啟已讀信正常、開啟未讀信後未讀標記消失；測試開過的那封已用 `gapi gmail modify --add-labels UNREAD` 改回未讀；主控台無錯誤；手機版不受影響。摘要試跑（`3f8502d9ef30`，只存本機不推送）約 15 秒完成，格式正確（6 封未讀分成「需要處理」與「其他」、同類通知合併、附來源與時間、沒有轉貼驗證碼）。
- 限制：這台 Mac 閒置 1 分鐘就睡，21:00 時 Mac 若在睡眠，摘要會等 Mac 醒來才補送（`pmset repeat` 只能設一個每日喚醒時間，已用在早上 06:48）；搬到常開的 Acer 後就沒有這個問題。
- 驗收：網頁郵件面板與郵件功能經使用者確認；今晚 21:00 第一次實際推送要再確認。

**手機訊息收集（2026-10-18 晚，主對話；已暫停）**
- 10-18 使用者決定「先割掉、不需要接」：已用 `scripts/install-msgcollect.sh --uninstall` 移除 LaunchAgent，刪除 `~/michael-data`（裡面 0 則訊息，從未取得權限）與紀錄檔，AGENTS.md 的手機訊息段落已拿掉。程式碼（`scripts/msgreader/`、`scripts/install-msgcollect.sh`、`scripts/msgs`）留在儲存庫，日後要接時重新安裝並開權限即可。以下是當時的設計紀錄：
- 使用者要讓 Michael 收到「手機上所有的訊息」，先只收集、不做任何動作，納入所有社群類 App（LINE、微信、IG、Threads、Facebook、Messenger、WhatsApp、Telegram、X、Discord、Snapchat、TikTok、Signal、KakaoTalk、Dcard、訊息）。
- 做法：`scripts/msgreader/main.swift` 編譯成 `~/michael-data/bin/michael-msgreader`（ad-hoc 簽章；**重新編譯後完整磁碟取用權限要重新加入**），LaunchAgent `local.michael.msgcollect` 每 2 分鐘執行 `collect`，存進 `~/michael-data/messages.sqlite`（資料夾權限 700，儲存庫外）。安裝／移除：`scripts/install-msgcollect.sh [--uninstall]`；紀錄 `~/Library/Logs/michael-msgcollect.log`。
- 來源：「訊息」App 的 `chat.db`（iMessage／簡訊全文，第一次回溯 7 天，文字在 attributedBody 時用 NSUnarchiver 解出）；通知中心紀錄（iPhone 轉到 Mac 的通知預覽，只收社群 App；Mac 的通知設定已列出 iPhone App，代表 iPhone 通知有轉到這台 Mac）。
- 查詢：`./scripts/msgs recent [--since 1d] [--app LINE]`、`stats`；只讀，驗證碼／密碼數字預設遮蔽。
- 現況：使用者說已開權限，但 Claude Code 的 shell 讀 `chat.db` 仍是 authorization denied，通知中心容器 `~/Library/Group Containers/group.com.apple.UserNotifications` 是 Operation not permitted。已請使用者把完整磁碟取用權限直接加給 `michael-msgreader`；**要用 launchd 執行來驗證**（`launchctl kickstart gui/$(id -u)/local.michael.msgcollect` 再看紀錄），從 Claude Code 的 shell 執行時，權限會算在 Claude App 身上。macOS 15 把通知資料庫移到受 TCC 保護的群組容器，可能開了權限也讀不到，尚待實測；iMessage／簡訊是比較確定的部分。IG 等 App 沒有開放讀取個人私訊的介面，只能靠通知預覽。

**8-5 新聞（2026-10-18 晚，主對話接手；版面預覽待使用者確認）**
- 使用者的決定：頭條以世界時事、重大新聞、財經為主（來源選了財經、國際、Google 新聞彙整）；追蹤主題＝台股與自選股、半導體與 AI、美股與總經，一天推一次、併在 08:30 盤前早報；另加每天 18:00 新聞摘要。
- `scripts/news`（RSS，不花模型額度，每來源快取 5 分鐘，存 `web/data/news-cache/`）：`headlines [--cat top|world|finance|all]`、`track [--since 24h]`。Google 新聞的焦點／國際／商業分類混了娛樂與聳動標題，所以頭條改用中央社（政治、兩岸、國際、財經）、BBC 中文、經濟日報；Google 新聞用在主題追蹤的關鍵字搜尋（自選股名稱自動加入，ETF 不加）。頭條約 1.6 秒、追蹤約 0.9 秒。
- `web/server.py`：新增 `/api/news?cat=`、`/api/news/track`；`/api/chat` 可帶 `effort`（low／medium／high）讓網頁固定功能指定思考深度。`app.js` 的 `ask()` 支援 `opts.effort`。
- 排程：盤前早報 `ed9e52e4463a` 提示詞改成用 `scripts/news` 取財經／國際頭條（不夠才上網補），並新增「🔎 追蹤主題」；新增 `fef8bb0b000c`「傍晚新聞摘要（18:00）」`59 17 * * *`、送 Telegram、reasoning low、提示詞 `prompts/news-digest.md`（只用 RSS 標題整理）。10-18 21:01 只存本機試跑一次，格式正確（國際 3、重大 2、財經 3、追蹤 2），試跑 job 已移除。
- 網頁版面：寬版新聞面板（約 900px，左：頭條清單＋全部／重大／國際／財經分頁；右：追蹤主題卡片、「三句話整理今天重點」（把目前頭條交給 Michael、不上網、effort low，實測約 18 秒）、收合的「深入查證」（原本的上網比對功能））。預覽是儲存庫外的完整副本，用 `.claude/launch.json` 的 `news-preview` 在 8701 埠執行；**使用者確認前不改 `web/static/index.html` 的版面**。
- 21:00 郵件摘要 10-18 20:59 第一次實際執行，狀態 ok、沒有送達錯誤（未讀 4 封）。
- 10-18 21:20 使用者回饋：Telegram 推送有收到；新聞要「直接跳一個頁面」而不是在對話區拉面板，並放圖片輔助理解。改版：
  - 新頁面 `/news`（`web/static/news.html`＋`news.js`，桌機雙欄、手機單欄）：焦點新聞大圖＋摘要、照片卡片 9 則、更多頭條清單、右欄「Michael 整理」（三句話，effort low，不上網）、追蹤主題、收合的「深入查證」（上網比對，effort 依內容）。首頁的「新聞」行星改成跳到 `/news`。
  - `scripts/news headlines --images`：BBC 用 RSS 縮圖（換成 800 寬），中央社／經濟日報抓文章頁 og:image（網站標誌視為沒圖），永久快取 `web/data/news-cache/og.json`；第一次約 1.1 秒、之後 0.06 秒，30 則約一半有照片。頭條也帶 RSS 摘要。
  - 原本的寬版面板預覽作廢。10-18 21:40 使用者說「版面看著還可以，先上線這版」：`news.html`／`news.js` 已放進 `web/static/`，首頁新聞行星改跳 `/news`（手機版同樣跳轉）；正式站實測焦點新聞、9 張照片卡、3 個追蹤主題都正常，主控台無錯誤。8701 預覽已停止並從 `.claude/launch.json` 移除。
- **行事曆新增（使用者 10-18 同意規則）**：`POST /api/calendar {title,date,start,end,location}` 經 `scripts/gapi calendar create` 寫入個人主日曆（OAuth 已含 calendar 權限），驗證名稱、格式、結束晚於開始（已測三種錯誤回 400，未實際建立行程）；網頁表單已上線（名稱／日期／開始–結束／地點，預設今天下一個整點起一小時）。使用者在預覽回報「讀不到輸入的行程名稱」：表單的名稱欄 id 用了 `calTitle`，和右側月曆卡標題撞名，程式讀到的是月曆標題；欄位改名為 `calNew*` 後，用攔截送出的方式驗證會送出輸入的名稱（沒有真的建立行程）。待使用者實際新增一筆驗收。口述或 Telegram 交代時先複述再建立（AGENTS.md 已更新）；修改刪除一律先確認。目前只支援有時段的行程（gapi 不支援全天）。

**8-6 手機版補完（2026-10-18 晚；預覽經使用者確認已上線，Tailscale 加密網址待使用者在帳號啟用 Serve）**
- 10-18 22:10 使用者回覆「預覽沒問題、連線成功」：手機版四項已複製到 `web/static/`（mobile.html、index.html、app.js、news.html、manifest.json、icons/）。Tailscale：Mac（macbook-air，100.91.95.14）與 iPhone（iphone-14-pro-max）已在同一 tailnet；`tailscale serve --bg --https=443 http://127.0.0.1:8700` 回覆「Serve is not enabled on your tailnet」，需要使用者打開 Tailscale 給的啟用連結同意後再執行一次。Tailscale CLI 在 `/Applications/Tailscale.app/Contents/MacOS/Tailscale`（App Store 版，需 GUI 在執行）。
- 10-18 23:15 使用者啟用 Serve 後設定完成：**https://macbook-air.tail9e5f91.ts.net**（tailnet only，`/` → http://127.0.0.1:8700；關閉：`tailscale serve --https=443 off`）。Mac 端實測 `/`、`/m`、`/news`、`/api/health`、manifest 都 200、憑證有效（第一次請求在等憑證簽發時失敗一次，之後正常）。Mac 的 Tailscale App 要保持執行並開機自動啟動，網址才會一直可用。**待使用者用 iPhone 實測**（Safari 開啟、加入主畫面、麥克風、新聞、行事曆）。
- 盤點發現：網頁只綁 127.0.0.1，**iPhone 實際上連不到**，之前的手機版都是在 Mac 上用手機尺寸模擬；iPhone Safari 也只在 HTTPS 下才能用麥克風。
- 使用者決定：用 **Tailscale** 讓 iPhone 連線（Mac 與 iPhone 各裝 App、用同一個帳號登入，帳號與授權由使用者操作）；接著由 Claude Code 執行 `tailscale serve` 把 127.0.0.1:8700 以 tailnet 內的 HTTPS 網址提供（不開 Funnel，不對公網開放；網頁伺服器仍只綁 127.0.0.1）。10-18 時 Mac 尚未安裝 Tailscale，已給使用者安裝步驟。
- 使用者選的四項功能（預覽副本在 8701，`.claude/launch.json` 的 `mobile-preview`）：
  - 到價提醒：手機台股面板加入與桌機相同 id 的 `#alertBox`（股票一列、方向＋價格＋新增一列），共用 app.js。
  - 新增行程：手機行事曆面板加入 `#calNew` 表單（同桌機 id，按鈕整列）。
  - 新聞入口：拿掉桌機與手機舊的新聞查證面板與假按鈕，app.js 移除 `runNews` 等舊程式；新聞一律走 `/news`。
  - 加入主畫面：`/static/manifest.json`（start_url `/`、standalone）、`/static/icons/`（Michael 光球圖示 180／192／512，用 Hermes venv 的 Pillow 產生）、三個頁面加上 apple-mobile-web-app 相關 meta；`news.html` 的上下邊距加上 safe-area。
- 預覽實測（375 寬）：到價提醒列出現有 2 條規則、表單無橫向溢出；新增行程預設今天下一個整點；新聞行星跳 `/news`；manifest 回 application/json；桌機首頁無主控台錯誤、台股與行事曆面板正常。

**搬到 Acer 的準備（2026-10-21，主對話；尚未實際搬）**
- 使用者的決定：Acer 用 WSL2（Ubuntu）、用 Tailscale 傳檔（Taildrop）、對話紀錄與記憶全部搬。
- Hermes 官方支援原生 Windows 與 WSL2（`curl -fsSL https://hermes-agent.nousresearch.com/install.sh | bash`）；官方 `hermes profile export/import` 會帶走 SOUL、設定、記憶、state.db（對話）、排程、技能，但**刻意排除所有憑證**（.env、auth.json、Google 授權檔等），實測匯出 16.7 MB。
- 新增：
  - `scripts/acer/export-from-mac.sh [--stop]`：檢查專案已全部提交 → git bundle（全部提交紀錄）＋官方 profile export＋web/data（不含快取）＋錄音，打成 `~/michael-transfer/michael-data-*.tar.gz`（含 SHA-256）；`.env` 與 Google 授權檔另打 `michael-secrets-*.tar.gz`（600）；並複製 `restore-on-acer.sh` 到旁邊。`--stop` 先停 Mac 的 gateway 與所有 LaunchAgent。
  - `scripts/acer/restore-on-acer.sh`：在 WSL 驗證 → clone 到 `~/michael-agent` → web/data → `hermes profile import --name michael` → 放回憑證 → 把 config.yaml 與 cron/jobs.json 裡的 `/Users/apple/michael-agent` 改成新路徑 → 錄音到 `~/michael-voice/ref`。
  - `scripts/acer/install-services-wsl.sh [--uninstall]`：`hermes gateway install`（systemd）、`michael-web.service`、`michael-pricewatch.timer`（每 5 分鐘）、偵測到 `~/michael-voice/qwen-cuda` 才裝 `michael-voice.service`。Acer 不需要保持清醒類服務（電源設永不睡眠）。
  - `scripts/voice/qwen_server_cuda.py`：官方 `qwen-tts`（PyTorch CUDA）版聲音服務，介面同 Mac 版，啟動時用 `create_voice_clone_prompt` 預先算好聲音特徵；不支援 bfloat16 的顯卡自動用 float16；`MICHAEL_VOICE_MODEL` 可改 0.6B。**未在 Acer 實測**。
  - `scripts/michael-tts` 改成優先用系統 ffmpeg、`mktemp` 改成 Mac／Linux 通用寫法。
  - `docs/acer-migration.md`：Windows 準備（驅動、電源、Tailscale）→ WSL2（systemd、`.wslconfig` memory 16GB／vmIdleTimeout=-1）→ Hermes → 打包傳檔還原 → Codex 重新登入與常駐服務（含 Windows 工作排程器開機啟動 WSL）→ Tailscale serve 換到 Acer、iPhone 重新加入主畫面 → 顯卡聲音 → 驗收清單 → 回到 Mac 的方法。
- 待使用者：提供 Acer 的 Windows 版本、顯卡型號與專用記憶體；準備好後照文件第 1–3 步做，第 4 步起可在 Acer 上請 Claude Code 協助。

**之後的順序（使用者 10-18 的決定）**
- 新聞：要單獨設計一個新聞版面（先做預覽給使用者確認才改 `web/`），並且要做到：查詢更快、更省；列出即時頭條清單（RSS，不花額度）；追蹤主題並推播；定時新聞摘要。
- 打電話：使用者想先了解用 iPhone「訊息」的可行性。已說明：Mac 的「訊息」App 可以自動傳 iMessage，但不能打電話；要像來電一樣響得改用 FaceTime，在通話中播放語音還要另裝虛擬音訊裝置；Michael 需要另一個 Apple ID（要使用者自己建立，Mac 的「訊息」App 一次只能登入一個帳號）；搬到 Acer（Windows）後不能用。另外兩個選項是 Twilio 真實電話（付費）和 Pushover 強力推播（約 5 美元）。尚未決定。

### 第 6 項：`.env` 清理（2026-10-18）

- 確認 `QQ_*` 已不在 michael `.env`；依使用者同意刪除 4 行 `SIGNAL_*`（備份 `backups/env.2026-10-18-before-signal-cleanup.bak`，權限 600）。gateway 重啟後 `~/.hermes/logs/gateway.log` 無任何 ERROR／WARNING，不再出現 Signal 連線失敗；michael 自己的記錄只剩 Telegram 連線過程的提示（Hermes 以 WARNING 等級記錄，非錯誤）。
- **順帶修好輔助模型**：對話標題產生與長對話摘要一直失敗（10-18 當天 55 筆 `no Codex OAuth token found`），導致長對話的舊訊息會被直接截掉、沒有摘要。原因：10-17 額度用完時，credential pool 把 Codex 登入標為「耗盡」，之後沒有自動解除；主對話不受影響，但輔助模型選不到可用的登入。處理：`hermes -p michael auth refresh openai-codex` 後 `hermes -p michael auth reset openai-codex`（只清除耗盡狀態，不刪登入），重啟 gateway。驗證：輔助警告 0 筆，`title_generation: using openai-codex (gpt-5.6-sol)`。
- **再發生時**（額度用完後輔助功能又失效、記錄出現 `no Codex OAuth token found`）：執行 `hermes -p michael auth reset openai-codex` 再 `hermes gateway restart`。
- 仍保留：`NOTION_API_TOKEN`、`NOTION_KEYRING` 兩行（與 Notion 相關、來源不明，未刪；`NOTION_API_KEY` 才是實際使用的）。

### 第 5 項：Notion 連線測試（2026-10-18，已完成）

- integration「michael agent」目前可讀 1 頁：「Getting Started」（Notion 預設新手頁，6 個區塊）。API 直接讀取正常。
- 新增 `scripts/notion`（唯讀）：`search [關鍵字]` 列出可讀頁面、`read "標題或 ID"` 讀成純文字大綱（含巢狀子區塊、`[x]`／`[ ]` 待辦狀態），找不到時列出可讀頁面並提示分享方式；AGENTS.md 已加入指令，筆記工具定為 Notion。
- **對話實測**（Telegram 同一路徑、gpt-5.6-sol）：「列出 Getting Started 的待辦與勾選狀態」→ 正確（1 已勾、4 未勾含 1 個子項目）。加入捷徑前 29 秒／6 次呼叫／14.1 萬 tokens（先讀 1.6 萬字的 Notion skill 說明）→ 加入後 13 秒／5.4 萬 tokens。

### 模型分工（2026-10-18）

- 使用者指定 Telegram 預設模型改為 `gpt-5.6-sol`：michael profile `model.default` 改為 `gpt-5.6-sol`（備份 `backups/config.yaml.2026-10-18-before-5.6.bak`），Telegram 與其他未指定模型的入口都用它。
- 網頁在 `web/server.py` 以 `WEB_PROVIDER`／`WEB_MODEL` 固定送 `openai-codex`／`gpt-6-sol`。實測 agent.log：預設路徑 `model=gpt-5.6-sol`、網頁 `model=gpt-6-sol`；gateway 重啟後 Telegram 13:35 重新連線。

### 第 4 項：Google 行事曆讀取（2026-10-18，已完成）

- OAuth token 有效（自動刷新）。帳號可存取 2 個日曆：個人主日曆（owner，10/11–11/18 間 0 筆行程）與 Google 內建「台灣的節慶假日」（`zh-tw.taiwan#holiday@group.v.calendar.google.com`，reader）。
- 用 Michael 的 google-workspace skill 以 `--calendar <id>` 讀到節慶日曆 6 筆（重陽節、10/25 台灣光復節、10/26 補假、冬至、行憲紀念日、元旦），證明讀取路徑可用。
- **對話實測**（API，背景服務中的 Michael）：問「接下來兩週有什麼行程與國定假日」，回答正確（主日曆無行程；10/25 光復節、10/26 補假、10/24–26 三天連假），並自行以人事行政總處資料核對、附來源與查詢時間。**成本偏高**：10 次模型呼叫、約 29.6 萬 tokens、128 秒——他花了多步摸索如何讀第二個日曆。可在 AGENTS.md 寫明日曆 ID 與指令以降低成本（待使用者同意）。
- 發現：10/26（一）光復節補假，台股休市判斷目前只看時間，未計國定假日；第 8 項可改用節慶日曆。
- **加速（使用者同意）**：AGENTS.md 新增「常用查詢的直接指令」與效率原則；新增 `scripts/gapi`（Google 指令捷徑）、`scripts/tws`（台股捷徑）。tw-stock 新增 `holidays`（證交所 OpenAPI 官方休市表）與 `isopen [日期]`（例：10/26 休市、2/12 僅結算無交易、1/2 開始交易日），已同步到 michael profile。
- **同一題的實測**：128 秒／29.6 萬 tokens → 48 秒／11.8 萬（加入日曆指令後）→ 46 秒／10.8 萬（加入休市指令後）。剩下的時間主要是 Codex 每次呼叫 4–22 秒，以及他仍會主動上網查證（規則寫了也不一定遵守）。
- **網頁依難度調整思考深度（使用者同意，已上線）**：`web/server.py` 的 `route_effort()` 以規則判斷（不另花模型額度）：寒暄或 12 字內 → `low`；含「分析／研究／比較／評估／規劃／為什麼…」、新聞查證或超過 150 字 → `high`；其餘 `medium`。透過 Hermes API `model_options.reasoning.effort` 送出，並以 `michael.route` 事件在系統紀錄顯示「思考深度：淺／中／深」。實測：簡單問題 low 與 medium 都約 10 秒（3 次呼叫），差別不大——簡單問題的時間主要是每次呼叫的固定延遲；深度只在複雜問題有差。Telegram 無法逐則判斷，維持預設。
- **網頁開休市改用證交所休市表（使用者同意，已上線）**：`/api/market` 回傳 `session`（盤前／盤中／已收盤／休市與下次開盤），假日名稱放在第二行；模擬驗證 10/23 收盤後與 10/24、10/26 → 下次開盤 10/27（二）、2/12 → 2/23（一）。
- 尚未做的加速選項：停用用不到的工具（工具說明佔每輪約 41 KB）；改用較快的模型。

### 第 7 項：開機自動啟動（2026-10-17 提前進行，10-18 已完成）

- **專案已搬到 `/Users/apple/michael-agent`**（原 `~/Documents/ChatGPT/michael agent`）。原因：macOS 隱私保護會擋 launchd 背景服務讀取「文件」資料夾——實測背景服務中 `ls`、`head` 讀專案都得到 `Operation not permitted`，Hermes 的終端工具（例如台股查詢）會因此失敗。Git 紀錄隨資料夾一起搬；michael profile 的 `terminal.cwd` 已改為新路徑。**Codex App 裡的專案需使用者改指到新位置。**
- **安裝**：`./scripts/install-autostart.sh`（可重複執行；`--uninstall` 移除）。
  - Hermes gateway：用官方 `hermes gateway install --start-now --start-on-login`，LaunchAgent `ai.hermes.gateway`，記錄在 `~/.hermes/logs/gateway.log`。
  - 網頁伺服器：LaunchAgent `local.michael.web`（`~/Library/LaunchAgents/local.michael.web.plist`），執行 `web/start.sh`，`KeepAlive` 當掉自動重開，記錄在 `~/Library/Logs/michael-web.log`。
- **語音套件自動修復**：Hermes 又在 10-17 建了新環境 `e985…`，`edge-tts` 再次回到 7.2.7。`web/start.sh` 啟動時若偵測到舊版會自動執行 `scripts/fix-voice.sh`；三個環境目前都是 7.3.1。
- **自測**：兩個服務由 launchd 啟動並在跑；8700、8642 都在聽；Telegram 已連線；透過 API 讓背景啟動的 Michael 用 tw-stock 查 0050（terminal 工具成功 2 次，回答 109.00 元、工作目錄 `/Users/apple/michael-agent`）；網頁語音合成 200；手動終止網頁伺服器後 1 秒內自動重啟。
- **不再需要手動開終端機**。手動控制：`launchctl kickstart -k gui/$(id -u)/local.michael.web`（重啟網頁）、`hermes gateway restart`（重啟 Hermes）。
- **待使用者驗收**：重新開機（或登出再登入）後，不開終端機直接打開 http://127.0.0.1:8700 對話，並在 Telegram 傳一則訊息。

### 第 3 項：網頁麥克風（2026-10-17，已完成）

- **錄音空檔錯誤已修**：`/api/stt` 收到空的或截斷的錄音時，原本整個 500（`av.error.EOFError`／`InvalidDataError`）；現在小於 1KB 直接回 400「錄音太短」，無法解碼回 400 並附原因；依 Content-Type 決定副檔名（Chrome webm、Safari mp4）。
- **幻覺過濾**：只剔除 Whisper 自評「多半無人說話且信心低」（no_speech_prob > 0.6 且 avg_logprob < -1）的片段，以及整句是已知幻覺句（如「謝謝觀看」）的結果；提示詞加入台積電、聯發科、鴻海、日月光、加權指數等詞。
- **自測（以 Edge TTS 產生語音轉成 webm 送 API）**：壞檔 → 400 提示；截斷錄音、2 秒靜音 → 空字串（不再亂編）；「台積電」→ 台積電；「幫我查一下聯發科今天的股價」→ 正確（原本誤聽為「連發科」）。
- **前端**：顯示伺服器的錯誤原因；麥克風權限被拒時提示到網址列允許；錄音最長 60 秒自動停止。
- **語音合成又壞過一次**：Hermes 在 10-17 11:04 建立新環境 `5f8c…`，`edge-tts` 回到 7.2.7（微軟 403），網頁與 Hermes 語音回覆都會失敗。已在新環境升級到 7.3.1；新增 `scripts/fix-voice.sh`（之後 Hermes 更新再執行一次即可），`web/start.sh` 改為選最新的 Hermes 環境並在版本過舊時提示。
- 同一時間 gateway 曾非正常結束（lifecycle ledger 記為 unclean exit），已重新啟動。
- **待使用者實測**：桌機版按麥克風說一句話 → 再按一次送出 → Michael 文字與語音回覆。
- **使用者實測（11:15–11:19）：辨識成功但沒有回覆。** 原因不在網頁：michael profile 的模型被改成 `stealth/space-bunny-alpha`（nous，已下架，回 404），發生在 10:58 之後、11:08 之前，時間點與 Hermes 桌面 App 重啟／環境重建（11:03–11:06）重疊，推測是桌面 App 改的；Telegram 同時段也失敗。已用 `hermes -p michael config set` 改回 `openai-codex`／`gpt-6-sol`（改前備份 `backups/config.yaml.2026-10-17-before-restore.bak`）並重啟 gateway。
- **ChatGPT Plus 5 小時額度已用完**（429，15:08 重置；本週剩 70%；另有 1 次可用的額度重置，是否使用由使用者決定）。額度與 Codex App 等共用，新聞研究耗量大。重置前 Michael 無法回覆，第 3 項需在額度恢復後再實測。
- **11:19 使用者在 Hermes 桌面 App 開啟了喚醒詞「hey hermes」**（michael config 出現 `wake_word.enabled: true`），桌面 App 會持續用 Mac 麥克風聆聽；如非刻意開啟可在 App 關閉。
- **手機錄音被打開**：Mac 有一個傳輸類型不明的輸入裝置「中正車銀優麥克風」，推測是透過接續互通共用的 iPhone 麥克風。網頁改為指定系統預設麥克風（`deviceId: ideal "default"`），並在系統紀錄寫出實際使用的麥克風名稱；若仍是 iPhone 會跳提示。
- **結案**：17:09 額度恢復後網頁對話回覆正常（Codex，4.1 秒）；使用者確認語音功能試用完畢。模型維持 Codex：使用者評估過「新增 Claude 為主力、三級分流」後決定先照舊（選項紀錄：Claude Pro 額度無法透過 Hermes 內建登入使用；可用官方外掛 `claude-subscription-directsdk` 走 Claude Code CLI 消耗 Pro 額度，或用 `ANTHROPIC_API_KEY` 按量計費；Hermes API 支援逐則指定 provider/model，可做網頁端三級分流）。

### 第 2 項：Telegram 實測紀錄（2026-10-17）

- 設定核對：`TELEGRAM_ALLOWED_USERS` 只有使用者本人 ID、`TELEGRAM_HOME_CHANNEL` 同為本人；michael 與預設 profile 都沒有任何 allow-all 設定，`gateway.allow_all_users: false`。未授權私訊者只會收到婉拒或配對碼（須使用者在 Mac 上核准），訊息不會交給模型處理；10/16 allowlist 為空時曾實際被擋下（`Unauthorized user`）。
- 實機測試：使用者從 Telegram 傳兩則訊息，皆收到回覆，使用者確認內容與語氣正確。

| 訊息 | 回應時間 | 模型呼叫 | 輸入／輸出 tokens | 快取命中 | 工具 |
|---|---|---|---|---|---|
| 你好，簡單介紹你自己 | 3.9 秒 | 1 | 20,111／70 | 18% | 無 |
| 日月光控股最近一個交易日收多少？ | 21.5 秒 | 3 | 69,443／464 | 86% | tw-stock（terminal 2 次） |

- Telegram 私訊沿用同一個對話 session（10/16 起累積），有前後文記憶。
- 未做第二帳號實測（選做）；如需再驗證「陌生人無法使用」，可請他人傳訊給 bot 確認收不到 Michael 的回答。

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
- 安全的遠端網頁入口：Mac 上已用 Tailscale Serve 提供 tailnet 內 HTTPS（10-18，待 iPhone 實測）；Acer 端尚未設定；網頁本身沒有登入保護，目前靠 tailnet 只限本人裝置。
- 主動提醒的實際準時送達（10/19 07:00 叫起床待驗收）、斷線重連、重啟後資料保留。開機自啟已於第 7 項完成。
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
