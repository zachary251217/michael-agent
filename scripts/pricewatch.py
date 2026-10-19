#!/usr/bin/env python3
"""台股到價提醒（不經模型、不花額度）：盤中每 5 分鐘由 LaunchAgent 呼叫 `check`，觸發就用 `hermes send` 推到 Telegram。

條件（存在 web/data/alerts.json，儲存庫不追蹤）：
  - 自訂價格門檻：某檔股票漲破／跌破某價格
  - 自選股漲停／跌停（開關）
  - 加權指數單日漲跌超過 N%（可關閉）
同一個條件當天只通知一次，隔天自動恢復監看。只讀報價，不涉及任何交易。

用法：
  pricewatch.py list
  pricewatch.py add <名稱或代號> above|below <價格>     例：add 台積電 below 2400
  pricewatch.py remove <規則 id>
  pricewatch.py limits on|off                           自選股漲跌停通知
  pricewatch.py index <百分比>|off                      加權指數大波動門檻，例：index 1.5
  pricewatch.py check [--force]                        檢查並推送（--force 不管是否盤中）
"""
import importlib.util
import json
import os
import subprocess
import sys
import time
import urllib.parse
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "web", "data")
ALERTS = os.path.join(DATA, "alerts.json")
WATCHLIST = os.path.join(DATA, "watchlist.json")
DEFAULT_WATCHLIST = ["2330", "2454", "2317", "0050"]
HERMES = os.path.expanduser("~/.local/bin/hermes")
OPS = {"above": "漲破", "below": "跌破"}

_spec = importlib.util.spec_from_file_location("tw_stock", os.path.join(ROOT, "skills", "finance", "tw-stock", "scripts", "tw_stock.py"))
tw = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tw)


def load():
    try:
        with open(ALERTS, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        data = {}
    data.setdefault("rules", [])
    data.setdefault("limits", True)
    data.setdefault("index_pct", 1.5)
    data.setdefault("fired", {"date": "", "keys": []})
    return data


def save(data):
    os.makedirs(DATA, exist_ok=True)
    tmp = ALERTS + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp, ALERTS)


def watchlist():
    try:
        with open(WATCHLIST, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return list(DEFAULT_WATCHLIST)


def today():
    return datetime.now(tw.TAIPEI).date().isoformat()


def fired_today(data):
    if data["fired"].get("date") != today():
        data["fired"] = {"date": today(), "keys": []}
    return data["fired"]["keys"]


def add_rule(token, op, price):
    if op not in OPS:
        raise ValueError("條件只能是 above（漲破）或 below（跌破）")
    price = float(price)
    if price <= 0:
        raise ValueError("價格必須大於 0")
    code, market = tw.resolve(token)
    if market is None:
        raise ValueError("找不到「%s」，請用股票代號或完整名稱" % token)
    name = next((r["name"] for r in tw.load_list() if r["code"] == code), code)
    data = load()
    rule = {"id": "%s-%s-%s" % (code, op, ("%g" % price).replace(".", "_")), "code": code, "name": name,
            "op": op, "price": price, "created": tw.now_str()}
    data["rules"] = [r for r in data["rules"] if r["id"] != rule["id"]] + [rule]
    save(data)
    return rule


def remove_rule(rule_id):
    data = load()
    before = len(data["rules"])
    data["rules"] = [r for r in data["rules"] if r["id"] != rule_id]
    save(data)
    return before != len(data["rules"])


def set_settings(limits=None, index_pct="keep"):
    data = load()
    if limits is not None:
        data["limits"] = bool(limits)
    if index_pct != "keep":
        data["index_pct"] = None if index_pct in (None, "off", "") else float(index_pct)
    save(data)
    return data


def _price(q):
    """有成交價用成交價；這次快照沒有成交價時，用最佳買賣價的中間值（再不行就用任一邊）。"""
    if q.get("last_trade"):
        return q["last_trade"]
    bid, ask = q.get("best_bid"), q.get("best_ask")
    if bid and ask:
        return round((bid + ask) / 2, 2)
    return bid or ask


def _taiex():
    url = tw.MIS_URL + "?" + urllib.parse.urlencode({"ex_ch": "tse_t00.tw", "json": "1", "delay": "0"})
    m = (tw.fetch_json(url).get("msgArray") or [{}])[0]
    last, prev = tw.num(m.get("z")), tw.num(m.get("y"))
    return (last, prev, round((last - prev) / prev * 100, 2)) if last and prev else (None, prev, None)


def in_session(now):
    mins = now.hour * 60 + now.minute
    return tw.is_open(now.date().isoformat())["trading"] and 9 * 60 <= mins <= 13 * 60 + 35


def evaluate(data):
    """回傳這次新觸發的 [(key, 訊息)]；不推送、不寫檔。"""
    rules, wl = data["rules"], watchlist()
    codes = list(dict.fromkeys([r["code"] for r in rules] + (wl if data["limits"] else [])))
    quotes = {q["code"]: q for q in tw.quote(codes)["results"]} if codes else {}
    done, hits = fired_today(data), []
    for r in rules:
        q = quotes.get(r["code"])
        p = q and _price(q)
        if p is None:
            continue
        if (r["op"] == "above" and p >= r["price"]) or (r["op"] == "below" and p <= r["price"]):
            hits.append((r["id"], "%s（%s）%s %s：目前 %s" % (r["name"], r["code"], OPS[r["op"]], "{:,g}".format(r["price"]), "{:,.2f}".format(p))))
    if data["limits"]:
        for code in wl:
            q = quotes.get(code)
            p = q and _price(q)
            if p is None:
                continue
            if q.get("limit_up") and p >= q["limit_up"]:
                hits.append(("limitup:" + code, "%s（%s）漲停 %s" % (q["name"], code, "{:,.2f}".format(q["limit_up"]))))
            if q.get("limit_down") and p <= q["limit_down"]:
                hits.append(("limitdown:" + code, "%s（%s）跌停 %s" % (q["name"], code, "{:,.2f}".format(q["limit_down"]))))
    if data["index_pct"]:
        last, _, pct = _taiex()
        if pct is not None and abs(pct) >= data["index_pct"]:
            hits.append(("index:" + ("up" if pct > 0 else "down"),
                         "加權指數%s %+.2f%%（目前 %s，門檻 %g%%）" % ("大漲" if pct > 0 else "大跌", pct, "{:,.2f}".format(last), data["index_pct"])))
    return [(k, m) for k, m in hits if k not in done]


def send(text):
    r = subprocess.run([HERMES, "-p", "michael", "send", "-t", "telegram", "-s", "⚠️ 台股提醒", text],
                       capture_output=True, text=True, timeout=60)
    return r.returncode == 0, (r.stderr or r.stdout).strip()[:200]


def check(force=False):
    now = datetime.now(tw.TAIPEI)
    if not force and not in_session(now):
        return {"skipped": "非盤中（%s）" % now.strftime("%Y-%m-%d %H:%M")}
    data = load()
    new = evaluate(data)
    sent = []
    for key, msg in new:
        ok, info = send(msg + "\n資料：證交所基本市況報導，%s（台灣時間）" % now.strftime("%H:%M"))
        if ok:
            fired_today(data).append(key)
            sent.append(msg)
        else:
            print("推送失敗：%s｜%s" % (msg, info), file=sys.stderr)
    save(data)
    return {"checked_at": tw.now_str(), "sent": sent}


def main(argv):
    cmd = argv[1] if len(argv) > 1 else "list"
    try:
        if cmd == "list":
            data = load()
            result = {"rules": data["rules"], "limits": data["limits"], "index_pct": data["index_pct"],
                      "fired_today": fired_today(data), "watchlist": watchlist()}
        elif cmd == "add" and len(argv) == 5:
            result = {"added": add_rule(argv[2], argv[3], argv[4])}
        elif cmd == "remove" and len(argv) == 3:
            result = {"removed": remove_rule(argv[2])}
        elif cmd == "limits" and len(argv) == 3 and argv[2] in ("on", "off"):
            result = set_settings(limits=argv[2] == "on")
        elif cmd == "index" and len(argv) == 3:
            result = set_settings(index_pct=argv[2])
        elif cmd == "check":
            result = check(force="--force" in argv)
        else:
            print(__doc__)
            return 2
    except Exception as e:  # 讓呼叫端（網頁、Michael）拿到可讀的錯誤
        result = {"error": "%s: %s" % (type(e).__name__, e)}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if "error" in result else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
