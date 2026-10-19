---
name: tw-stock
description: 台股（上市／上櫃）唯讀查詢：中文名稱或代號搜尋、盤中即時報價、最近交易日收盤，資料來自證交所與櫃買中心官方公開資料。
version: 0.1.0
author: Michael Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Taiwan, Stocks, TWSE, TPEx, Finance, 台股]
    category: finance
    related_skills: [stocks]
---

# 台股查詢 (tw-stock)

唯讀。只查詢與整理行情，**絕不下單、轉帳或連接券商帳號**。

## 何時使用

- 使用者用中文名稱或代號問台股價格，例如「台積電現在多少」「2454 今天漲多少」
- 需要把股票名稱轉成代號
- 需要最近一個交易日的收盤、漲跌、成交量
- 監看／提醒排程中需要取得台股價格

美股、加密貨幣或歷史 K 線改用 `stocks` skill（台股代號加 `.TW`／`.TWO`，例如 `2330.TW`）。

## 執行方式

透過 terminal 工具執行，只需 Python 3.8+ 標準函式庫，不需 API 金鑰：

```
python3 <本 skill 目錄>/scripts/tw_stock.py search 台積電
python3 <本 skill 目錄>/scripts/tw_stock.py quote 2330 聯發科 6488
python3 <本 skill 目錄>/scripts/tw_stock.py daily 0050
python3 <本 skill 目錄>/scripts/tw_stock.py isopen 2026-10-26   # 某天是否開市（預設今天）
python3 <本 skill 目錄>/scripts/tw_stock.py holidays            # 證交所公告的今年休市日期
```

若系統 `python3` 版本過舊或不存在，改用 Hermes 自帶的 Python。

## 回報規則

- 每次回報價格都要附上 `source` 與 `quote_time`／`fetched_at`（台灣時間）。
- `last_trade` 為空代表尚未成交（盤前、暫停交易或冷門股），要明講，不可把參考價說成成交價。
- 台股交易時間為週一至週五 09:00–13:30，國定假日與春節封關依證交所休市表（`isopen`／`holidays`）；非交易時間回報「最近一個交易日」的資料並說明。
- 指令回傳 `error` 時，如實說明查詢失敗，不要自行推測價格。
