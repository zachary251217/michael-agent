#!/usr/bin/env python3
"""台股唯讀查詢：名稱／代號搜尋、即時報價、當日收盤。只用標準函式庫。

資料來源：
- 證交所 OpenAPI  https://openapi.twse.com.tw/v1/exchangeReport/STOCK_DAY_ALL （上市日資料）
- 櫃買中心 OpenAPI https://www.tpex.org.tw/openapi/v1/tpex_mainboard_quotes （上櫃日資料）
- 證交所基本市況報導 https://mis.twse.com.tw/stock/api/getStockInfo.jsp （盤中即時，約 5 秒延遲）
"""
import json
import os
import ssl
import sys
import tempfile
import time
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

TWSE_DAILY = "https://openapi.twse.com.tw/v1/exchangeReport/STOCK_DAY_ALL"
TPEX_DAILY = "https://www.tpex.org.tw/openapi/v1/tpex_mainboard_quotes"
MIS_URL = "https://mis.twse.com.tw/stock/api/getStockInfo.jsp"
TAIPEI = timezone(timedelta(hours=8))
CACHE_PATH = os.path.join(tempfile.gettempdir(), "michael_tw_stock_list.json")
CACHE_TTL = 6 * 3600


def now_str():
    return datetime.now(TAIPEI).strftime("%Y-%m-%d %H:%M:%S")


def _ssl_context():
    # Python 3.13+ 預設啟用 VERIFY_X509_STRICT，證交所憑證缺 Subject Key Identifier 會被拒絕。
    # 仍完整驗證憑證鏈與主機名稱，只取消嚴格模式這一項。
    ctx = ssl.create_default_context()
    ctx.verify_flags &= ~getattr(ssl, "VERIFY_X509_STRICT", 0)
    return ctx


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=20, context=_ssl_context()) as resp:
        return json.loads(resp.read().decode("utf-8-sig"))


def roc_to_iso(d):
    # 證交所日期為民國年，例如 1151014 -> 2026-10-14
    try:
        return "%d-%s-%s" % (int(d[:-4]) + 1911, d[-4:-2], d[-2:])
    except (ValueError, TypeError):
        return d


def load_list():
    """回傳 [{code, name, market, close, change, volume, date}]，快取 6 小時。"""
    try:
        if time.time() - os.path.getmtime(CACHE_PATH) < CACHE_TTL:
            with open(CACHE_PATH, encoding="utf-8") as f:
                return json.load(f)
    except (OSError, ValueError):
        pass
    rows = []
    for r in fetch_json(TWSE_DAILY):
        rows.append({"code": r.get("Code"), "name": r.get("Name"), "market": "上市",
                     "close": r.get("ClosingPrice"), "change": r.get("Change"),
                     "volume": r.get("TradeVolume"), "date": roc_to_iso(r.get("Date", ""))})
    try:
        for r in fetch_json(TPEX_DAILY):
            rows.append({"code": r.get("SecuritiesCompanyCode"), "name": r.get("CompanyName"), "market": "上櫃",
                         "close": r.get("Close"), "change": r.get("Change"),
                         "volume": r.get("TradingShares"), "date": roc_to_iso(r.get("Date", ""))})
    except Exception:  # 櫃買失敗時仍回傳上市資料
        pass
    try:
        with open(CACHE_PATH, "w", encoding="utf-8") as f:
            json.dump(rows, f, ensure_ascii=False)
    except OSError:
        pass
    return rows


def search(query):
    q = query.strip().upper()
    rows = load_list()
    exact = [r for r in rows if r["code"] == q or r["name"] == query.strip()]
    partial = [r for r in rows if r not in exact and (q in (r["code"] or "") or query.strip() in (r["name"] or ""))]
    return {"query": query, "results": (exact + partial)[:15],
            "source": "證交所／櫃買中心 OpenAPI（日資料）", "fetched_at": now_str()}


def resolve(token):
    """名稱或代號 -> (code, market)。"""
    rows = load_list()
    t = token.strip()
    for r in rows:
        if r["code"] == t.upper() or r["name"] == t:
            return r["code"], r["market"]
    for r in rows:
        if t in (r["name"] or ""):
            return r["code"], r["market"]
    return t.upper(), None


def num(v):
    try:
        f = float(v)
        return f if f > 0 else None
    except (TypeError, ValueError):
        return None


def quote(tokens):
    resolved = [resolve(t) for t in tokens]
    channels = []
    for code, market in resolved:
        if market == "上櫃":
            channels.append("otc_%s.tw" % code)
        elif market == "上市":
            channels.append("tse_%s.tw" % code)
        else:
            channels += ["tse_%s.tw" % code, "otc_%s.tw" % code]
    url = MIS_URL + "?" + urllib.parse.urlencode({"ex_ch": "|".join(channels), "json": "1", "delay": "0"})
    out = []
    for m in fetch_json(url).get("msgArray", []):
        # z 只有在該次快照剛好撮合時才有值；平時以 pz（最近一筆成交價）補上，且需當日已有成交量
        last = num(m.get("z"))
        if last is None and num(m.get("v")):
            last = num(m.get("pz"))
        prev = num(m.get("y"))
        if last is None:  # 盤前或該筆無成交時，以最佳買價參考
            bid = (m.get("b") or "").split("_")[0]
            ref = num(bid)
        else:
            ref = last
        # 漲跌只依實際成交價計算，避免把盤前買價誤報成漲跌
        change = round(last - prev, 2) if last and prev else None
        out.append({
            "code": m.get("c"), "name": m.get("n"), "market": "上市" if m.get("ex") == "tse" else "上櫃",
            "last_trade": last, "reference_price_if_no_trade": None if last else ref,
            "prev_close": prev, "open": num(m.get("o")), "high": num(m.get("h")), "low": num(m.get("l")),
            "change": change, "change_pct": round(change / prev * 100, 2) if change is not None and prev else None,
            "best_bid": num((m.get("b") or "").split("_")[0]), "best_ask": num((m.get("a") or "").split("_")[0]),
            "volume_lots": m.get("v"), "limit_up": num(m.get("u")), "limit_down": num(m.get("w")),
            "quote_time": "%s %s" % (m.get("d"), m.get("t")),
        })
    return {"results": out, "source": "證交所基本市況報導 mis.twse.com.tw（盤中約 5 秒延遲）",
            "fetched_at": now_str(),
            "note": "last_trade 為空代表這次快照沒有成交價（盤前、暫停或資料源空白），請改報最佳買賣價 best_bid／best_ask，不可當作成交價"}


def daily(tokens):
    rows = load_list()
    out = []
    for t in tokens:
        code, _ = resolve(t)
        out += [r for r in rows if r["code"] == code]
    return {"results": out, "source": "證交所／櫃買中心 OpenAPI（最近一個交易日收盤）", "fetched_at": now_str()}


USAGE = """用法：
  tw_stock.py search <名稱或代號>        例：search 台積電
  tw_stock.py quote <名稱或代號> [...]   盤中即時報價，例：quote 2330 聯發科
  tw_stock.py daily <名稱或代號> [...]   最近一個交易日收盤資料"""


def main(argv):
    if len(argv) < 3 or argv[1] not in ("search", "quote", "daily"):
        print(USAGE)
        return 2
    try:
        if argv[1] == "search":
            result = search(" ".join(argv[2:]))
        elif argv[1] == "quote":
            result = quote(argv[2:])
        else:
            result = daily(argv[2:])
    except Exception as e:  # 網路或格式錯誤時回傳 JSON，讓代理說明缺口
        result = {"error": "%s: %s" % (type(e).__name__, e), "fetched_at": now_str()}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if "error" in result else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
