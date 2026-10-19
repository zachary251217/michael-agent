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
TWSE_HOLIDAYS = "https://openapi.twse.com.tw/v1/holidaySchedule/holidaySchedule"
TWSE_T86 = "https://www.twse.com.tw/rwd/zh/fund/T86"  # 三大法人買賣超日報（上市，可指定日期）
TPEX_3INSTI = "https://www.tpex.org.tw/openapi/v1/tpex_3insti_daily_trading"  # 三大法人（上櫃，最近一日）
TPEX_DAILY = "https://www.tpex.org.tw/openapi/v1/tpex_mainboard_quotes"
MIS_URL = "https://mis.twse.com.tw/stock/api/getStockInfo.jsp"
TAIPEI = timezone(timedelta(hours=8))
CACHE_PATH = os.path.join(tempfile.gettempdir(), "michael_tw_stock_list.json")
CACHE_TTL = 6 * 3600
HOLIDAY_CACHE = os.path.join(tempfile.gettempdir(), "michael_tw_holidays.json")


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


def holidays():
    """證交所公告的當年度市場開休市日期（官方），快取 1 天。
    名稱含「開始交易／最後交易」的是有交易的特別日，其餘（含「僅辦理結算交割」）為休市。"""
    try:
        if time.time() - os.path.getmtime(HOLIDAY_CACHE) < 86400:
            with open(HOLIDAY_CACHE, encoding="utf-8") as f:
                return json.load(f)
    except (OSError, ValueError):
        pass
    rows = []
    for r in fetch_json(TWSE_HOLIDAYS):
        name = (r.get("Name") or "").strip()
        rows.append({"date": roc_to_iso(r.get("Date", "")), "weekday": r.get("Weekday"), "name": name,
                     "trading": "開始交易" in name or "最後交易" in name,
                     "note": (r.get("Description") or "").replace("<br>", " ").strip()})
    result = {"days": rows, "source": "證交所 OpenAPI 市場開休市日期（holidaySchedule）", "fetched_at": now_str()}
    try:
        with open(HOLIDAY_CACHE, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False)
    except OSError:
        pass
    return result


def is_open(day=None):
    """某天（YYYY-MM-DD，預設今天台北時間）台股是否開市：週一至週五且不在證交所休市表內。"""
    d = datetime.strptime(day, "%Y-%m-%d").date() if day else datetime.now(TAIPEI).date()
    info = holidays()
    hit = next((x for x in info["days"] if x["date"] == d.isoformat()), None)
    if hit:
        trading = hit["trading"]
        reason = hit["name"]
    else:
        trading = d.weekday() < 5
        reason = "一般交易日" if trading else "週末"
    return {"date": d.isoformat(), "trading": trading, "reason": reason,
            "hours": "09:00–13:30" if trading else None, "source": info["source"], "fetched_at": info["fetched_at"]}


def indices():
    """加權指數、櫃買指數：最新成交（盤前為空）與昨收。"""
    url = MIS_URL + "?" + urllib.parse.urlencode({"ex_ch": "tse_t00.tw|otc_o00.tw", "json": "1", "delay": "0"})
    out = []
    for m in fetch_json(url).get("msgArray", []):
        last, prev = num(m.get("z")), num(m.get("y"))
        chg = round(last - prev, 2) if last and prev else None
        out.append({"name": "加權指數" if m.get("c") == "t00" else "櫃買指數", "last": last, "prev_close": prev,
                    "change": chg, "change_pct": round(chg / prev * 100, 2) if chg is not None else None,
                    "quote_time": "%s %s" % (m.get("d"), m.get("t"))})
    return {"results": out, "source": "證交所基本市況報導 mis.twse.com.tw", "fetched_at": now_str(),
            "note": "盤前 last 為空，prev_close 為最近一個交易日收盤"}


def _lots(v):
    """股數字串（含千分位）→ 張（四捨五入）。"""
    try:
        return round(int(str(v).replace(",", "").strip()) / 1000)
    except ValueError:
        return None


def institutional(tokens):
    """自選股的三大法人買賣超（張）：上市用證交所 T86，從今天往前找最近一個已公布的交易日；上櫃用櫃買中心最近一日。"""
    wanted = [resolve(t) for t in tokens]
    out, twse_date = {}, None
    if any(m != "上櫃" for _, m in wanted):
        d = datetime.now(TAIPEI).date()
        for _ in range(12):
            if is_open(d.isoformat())["trading"]:
                url = TWSE_T86 + "?" + urllib.parse.urlencode({"date": d.strftime("%Y%m%d"), "selectType": "ALLBUT0999", "response": "json"})
                j = fetch_json(url)
                if j.get("stat") == "OK" and j.get("data"):
                    f = j["fields"]
                    col = lambda name: f.index(name)
                    for r in j["data"]:
                        code = r[0].strip()
                        if any(code == c for c, _ in wanted):
                            out[code] = {"code": code, "name": r[1].strip(), "market": "上市", "date": d.isoformat(),
                                         "foreign": _lots(r[col("外陸資買賣超股數(不含外資自營商)")]),
                                         "trust": _lots(r[col("投信買賣超股數")]),
                                         "dealer": _lots(r[col("自營商買賣超股數")]),
                                         "total": _lots(r[col("三大法人買賣超股數")])}
                    twse_date = d.isoformat()
                    break
            d -= timedelta(days=1)
    if any(m in ("上櫃", None) for _, m in wanted):
        for r in fetch_json(TPEX_3INSTI):
            code = r.get("SecuritiesCompanyCode")
            if any(code == c for c, _ in wanted) and code not in out:
                out[code] = {"code": code, "name": r.get("CompanyName"), "market": "上櫃", "date": roc_to_iso(r.get("Date", "")),
                             "foreign": _lots(r.get("Foreign Investors include Mainland Area Investors (Foreign Dealers excluded)-Difference")),
                             "trust": _lots(r.get("SecuritiesInvestmentTrustCompanies-Difference")),
                             "dealer": _lots(r.get("Dealers-Difference")),
                             "total": _lots(r.get("TotalDifference"))}
    return {"results": [out[c] for c, _ in wanted if c in out], "unit": "張（正數買超、負數賣超）",
            "twse_date": twse_date, "source": "證交所三大法人買賣超日報（T86）／櫃買中心三大法人買賣明細", "fetched_at": now_str()}


USAGE = """用法：
  tw_stock.py search <名稱或代號>        例：search 台積電
  tw_stock.py quote <名稱或代號> [...]   盤中即時報價，例：quote 2330 聯發科
  tw_stock.py daily <名稱或代號> [...]   最近一個交易日收盤資料
  tw_stock.py holidays                  證交所公告的今年休市日期
  tw_stock.py isopen [YYYY-MM-DD]       某天是否開市（預設今天）
  tw_stock.py institutional <名稱或代號> [...]  三大法人買賣超（張，最近一個已公布交易日）
  tw_stock.py indices                   加權指數、櫃買指數（最新與昨收）"""


def main(argv):
    if argv[1:2] in (["holidays"], ["isopen"], ["indices"]):
        pass
    elif len(argv) < 3 or argv[1] not in ("search", "quote", "daily", "institutional"):
        print(USAGE)
        return 2
    try:
        if argv[1] == "holidays":
            result = holidays()
        elif argv[1] == "isopen":
            result = is_open(argv[2] if len(argv) > 2 else None)
        elif argv[1] == "indices":
            result = indices()
        elif argv[1] == "institutional":
            result = institutional(argv[2:])
        elif argv[1] == "search":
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
