"""Michael 網頁 MVP 的本機伺服器（只綁 127.0.0.1）。

- /api/chat   轉送到 Hermes API server（/p/michael/v1/chat/completions，串流）
- /api/tts    專屬聲音（Qwen3-TTS，127.0.0.1:8710，wav），失敗時改用 Edge TTS（mp3）
- /api/stt    本機 faster-whisper 語音轉文字
- /api/stocks 台股即時報價（使用專案內 tw-stock skill）
- /api/market 加權指數、櫃買指數（證交所基本市況報導）與依證交所休市表判斷的開休市狀態
- /api/calendar Google 日曆（個人主日曆＋台灣的節慶假日，經 scripts/gapi）；POST 在個人主日曆新增行程（網頁表單按新增時）
- /api/mail    Gmail 主要分頁最新信件與未讀數；/api/mail/{id} 讀全文並標成已讀（經 scripts/mail，不寄、不刪）
- /m          手機版頁面
- /news       新聞頁（頭條附照片、追蹤主題、Michael 整理）
- /api/watchlist 自選股清單（存在 web/data/watchlist.json）
- /api/alerts  到價提醒規則與設定（與 scripts/pricewatch.py 共用 web/data/alerts.json）
- /api/reminders Hermes 排程提醒清單（唯讀）
- /api/news    即時頭條（RSS，不花模型額度）；/api/news/track 追蹤主題的新消息（經 scripts/news）

金鑰從 Hermes michael profile 的 .env 讀取，不寫入此儲存庫。
需用 Hermes 的 Python 執行（內含 aiohttp、edge_tts、faster_whisper）。
"""
import asyncio
import importlib.machinery
import importlib.util
import json
import os
import re
import tempfile
from pathlib import Path

import aiohttp
from aiohttp import web

ROOT = Path(__file__).resolve().parent
STATIC = ROOT / "static"
DATA = ROOT / "data"
WATCHLIST = DATA / "watchlist.json"
PROFILE_ENV = Path.home() / ".hermes" / "profiles" / "michael" / ".env"
HERMES_URL = os.environ.get("MICHAEL_HERMES_URL", "http://127.0.0.1:8642/p/michael/v1/chat/completions")
HOST, PORT = "127.0.0.1", int(os.environ.get("MICHAEL_WEB_PORT", "8700"))
WEB_PROVIDER, WEB_MODEL = "openai-codex", "gpt-6-sol"
TTS_VOICE = "zh-TW-YunJheNeural"
STT_PROMPT = "以下是繁體中文的句子，可能提到台積電、聯發科、鴻海、日月光、台股、加權指數、行事曆、提醒、新聞。"
# Whisper 在幾乎無聲時常吐出的固定句子（含照抄提示詞），視為沒有辨識到內容
STT_HALLUCINATIONS = ("謝謝觀看", "謝謝收看", "謝謝大家", "請不吝點贊訂閱轉發打賞支持明鏡與點點欄目", "字幕由Amaraorg社區提供", "中文字幕")
DEFAULT_WATCHLIST = ["2330", "2454", "2317", "0050"]

_spec = importlib.util.spec_from_file_location(
    "tw_stock", ROOT.parent / "skills" / "finance" / "tw-stock" / "scripts" / "tw_stock.py")
tw_stock = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tw_stock)

# 到價提醒的規則與設定（與 LaunchAgent 執行的 scripts/pricewatch.py 共用同一份 web/data/alerts.json）
_pw_spec = importlib.util.spec_from_file_location("pricewatch", ROOT.parent / "scripts" / "pricewatch.py")
pricewatch = importlib.util.module_from_spec(_pw_spec)
_pw_spec.loader.exec_module(pricewatch)

# 新聞頭條與主題追蹤（scripts/news，只用 RSS）
news = importlib.util.module_from_spec(importlib.util.spec_from_loader(
    "news", importlib.machinery.SourceFileLoader("news", str(ROOT.parent / "scripts" / "news"))))
news.__spec__.loader.exec_module(news)

_whisper = None
_whisper_lock = asyncio.Lock()


def api_key():
    for line in PROFILE_ENV.read_text(encoding="utf-8").splitlines():
        if line.startswith("API_SERVER_KEY="):
            return line.split("=", 1)[1].strip()
    raise RuntimeError("michael profile 的 .env 沒有 API_SERVER_KEY")


async def index(_):
    return web.FileResponse(STATIC / "index.html")


async def news_page(_):
    return web.FileResponse(STATIC / "news.html")


async def mobile(_):
    return web.FileResponse(STATIC / "mobile.html")


# 依問題難度決定思考深度（不換模型，只調 Codex 的 reasoning effort；規則判斷，不另外花模型額度）
EFFORT_LABEL = {"low": "淺", "medium": "中", "high": "深"}
# 使用者 10-19 要求「最久 30 秒內回覆」並選擇「預設淺思考，說『深入』才想深」
DEEP_WORDS = ("深入", "詳細分析", "完整分析", "仔細研究", "深度分析", "請幫我蒐集並驗證")


def route_effort(text):
    t = (text or "").strip()
    return "high" if any(w in t for w in DEEP_WORDS) else "low"


# 網頁與 Telegram 共用同一段對話：一般對話接續使用者 Telegram 私訊的 Hermes session（history 由 Hermes 從 state.db 載入）
STATE_DB = Path.home() / ".hermes" / "profiles" / "michael" / "state.db"


def env_value(name):
    for line in PROFILE_ENV.read_text(encoding="utf-8").splitlines():
        if line.startswith(name + "="):
            return line.split("=", 1)[1].strip()
    return ""


def shared_session_id():
    """使用者 Telegram 私訊目前的 session id；找不到（還沒用過 Telegram）就回空字串，照舊各自一段。"""
    import sqlite3
    chat = env_value("TELEGRAM_HOME_CHANNEL")
    if not chat or not STATE_DB.exists():
        return ""
    try:
        db = sqlite3.connect("file:%s?mode=ro" % STATE_DB, uri=True, timeout=2)
        row = db.execute("select id from sessions where source = 'telegram' and session_key = ? "
                         "order by started_at desc limit 1", ("agent:michael:telegram:dm:" + chat,)).fetchone()
        db.close()
        return row[0] if row else ""
    except Exception:
        return ""


async def chat(request):
    body = await request.json()
    messages = body.get("messages", [])
    last = next((m.get("content", "") for m in reversed(messages) if m.get("role") == "user"), "")
    # 網頁的固定功能（例如新聞整理）可以指定深度；一般對話依內容判斷
    effort = body.get("effort") if body.get("effort") in EFFORT_LABEL else route_effort(last if isinstance(last, str) else "")
    # 網頁固定用 gpt-6-sol；Telegram 等其他入口用 michael profile 的預設模型（gpt-5.6-sol）
    headers = {"Authorization": "Bearer " + api_key()}
    sid = shared_session_id() if body.get("shared") else ""
    if sid:   # 接續 Telegram 那段對話：只送這一句，之前的對話由 Hermes 從 state.db 載入
        headers["X-Hermes-Session-Id"] = sid
        messages = [m for m in messages if m.get("role") == "user"][-1:]
    if body.get("call"):   # 手機通話模式：回覆會直接念出來，要口語、簡短（臨時指示，不寫進對話紀錄）
        messages = [{"role": "system", "content": "使用者正在跟你語音通話，回覆會直接念出來：用口語回答，一到三句、不要條列、不念網址或程式碼；需要較久的查詢先說一句「我查一下」再回答。"}] + messages
    payload = {"provider": WEB_PROVIDER, "model": WEB_MODEL, "messages": messages, "stream": True,
               "model_options": {"reasoning": {"effort": effort}}}
    resp = web.StreamResponse(headers={"Content-Type": "text/event-stream", "Cache-Control": "no-cache"})
    await resp.prepare(request)
    # 先告訴網頁這則用了哪個深度，顯示在系統紀錄
    await resp.write(("event: michael.route\ndata: %s\n\n" % json.dumps(
        {"effort": effort, "label": EFFORT_LABEL[effort], "shared": bool(sid)}, ensure_ascii=False)).encode())
    timeout = aiohttp.ClientTimeout(total=None, sock_read=600)
    try:
        async with aiohttp.ClientSession(timeout=timeout) as s:
            async with s.post(HERMES_URL, json=payload, headers=headers) as up:
                if up.status != 200:
                    detail = (await up.text())[:300]
                    await resp.write(("event: error\ndata: %s\n\n" % json.dumps(
                        {"error": "Hermes 回應 %d：%s" % (up.status, detail)}, ensure_ascii=False)).encode())
                    return resp
                async for chunk in up.content.iter_any():
                    await resp.write(chunk)
    except aiohttp.ClientConnectorError:
        await resp.write(("event: error\ndata: %s\n\n" % json.dumps(
            {"error": "連不到 Hermes（請確認 hermes gateway 正在執行）"}, ensure_ascii=False)).encode())
    return resp


async def health(_):
    try:
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=4)) as s:
            async with s.get(HERMES_URL.split("/p/")[0] + "/health") as r:
                return web.json_response({"hermes": r.status == 200})
    except aiohttp.ClientError:
        return web.json_response({"hermes": False})


# 使用者 10-20 選定：網頁與 Telegram 都用專屬聲音（Qwen3-TTS＋使用者錄音，scripts/voice/qwen_server.py）；
# 服務沒開、失敗或超過 120 秒就改用 Edge 雲哲。要暫時改回 Edge，把 CUSTOM_VOICE 改成 False。
CUSTOM_VOICE = True
VOICE_URL = "http://127.0.0.1:8710/tts"


async def tts(request):
    import edge_tts
    text = ((await request.json()).get("text") or "").strip()[:2000]
    if not text:
        raise web.HTTPBadRequest(text="empty text")
    if CUSTOM_VOICE:
        try:
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=120)) as s:
                async with s.post(VOICE_URL, data=text.encode("utf-8"), headers={"Content-Type": "text/plain; charset=utf-8"}) as r:
                    if r.status == 200:
                        return web.Response(body=await r.read(), content_type="audio/wav")
        except (aiohttp.ClientError, asyncio.TimeoutError):
            pass
    fd, path = tempfile.mkstemp(suffix=".mp3")
    os.close(fd)
    try:
        await edge_tts.Communicate(text, voice=TTS_VOICE).save(path)
        return web.Response(body=Path(path).read_bytes(), content_type="audio/mpeg")
    finally:
        os.unlink(path)


def _transcribe(path):
    global _whisper
    if _whisper is None:
        from faster_whisper import WhisperModel
        _whisper = WhisperModel("small", device="cpu", compute_type="int8")
    segs, _ = _whisper.transcribe(path, language="zh", initial_prompt=STT_PROMPT, vad_filter=True)
    # 只剔除 Whisper 自己判斷「多半沒人說話且信心低」的片段（標準門檻）
    text = "".join(s.text for s in segs if not (s.no_speech_prob > .6 and s.avg_logprob < -1)).strip()
    return "" if _is_hallucination(text) else text


def _is_hallucination(text):
    core = re.sub(r"[\s，。、！？,.!?：:；;「」]", "", text)
    # 整句只是已知幻覺句的片段才剔除；真的說話內容即使含「訂閱」等字也保留
    return not core or any(core in h for h in STT_HALLUCINATIONS)


AUDIO_SUFFIX = {"audio/webm": ".webm", "audio/ogg": ".ogg", "audio/mp4": ".m4a", "audio/mpeg": ".mp3", "audio/wav": ".wav"}


async def stt(request):
    audio = await request.read()
    if len(audio) < 1000:   # 按一下就放開時，瀏覽器會送出空的或只有檔頭的錄音
        return web.json_response({"error": "錄音太短或是空的，請按住多說一點再送出"}, status=400)
    # Chrome 錄成 webm、Safari 錄成 mp4；依格式給副檔名，方便解碼器判斷
    fd, path = tempfile.mkstemp(suffix=AUDIO_SUFFIX.get(request.content_type, ".webm"))
    with os.fdopen(fd, "wb") as f:
        f.write(audio)
    try:
        async with _whisper_lock:
            text = await asyncio.to_thread(_transcribe, path)
        return web.json_response({"text": text})
    except Exception as e:  # 錄音檔截斷或格式無法解碼（例如 av.error.EOFError）
        return web.json_response({"error": "錄音檔無法辨識（%s），請再錄一次" % type(e).__name__}, status=400)
    finally:
        os.unlink(path)


def read_watchlist():
    try:
        return json.loads(WATCHLIST.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return list(DEFAULT_WATCHLIST)


async def stocks(request):
    codes = [c for c in request.query.get("codes", "").split(",") if c.strip()] or read_watchlist()
    try:
        return web.json_response(await asyncio.to_thread(tw_stock.quote, codes))
    except Exception as e:  # 網路或資料來源錯誤，交給前端顯示
        return web.json_response({"error": "%s: %s" % (type(e).__name__, e)}, status=502)


INDICES = (("tse_t00.tw", "加權"), ("otc_o00.tw", "櫃買"))


def _market():
    url = tw_stock.MIS_URL + "?" + tw_stock.urllib.parse.urlencode(
        {"ex_ch": "|".join(ch for ch, _ in INDICES), "json": "1", "delay": "0"})
    names = dict((ch.split("_")[1].split(".")[0], n) for ch, n in INDICES)
    out = []
    for m in tw_stock.fetch_json(url).get("msgArray", []):
        last, prev = tw_stock.num(m.get("z")), tw_stock.num(m.get("y"))
        chg = round(last - prev, 2) if last and prev else None
        out.append({"code": m.get("c"), "name": names.get(m.get("c"), m.get("n")), "last": last, "prev_close": prev,
                    "change": chg, "change_pct": round(chg / prev * 100, 2) if chg is not None else None,
                    "quote_time": "%s %s" % (m.get("d"), m.get("t"))})
    return {"indices": out, "session": _session(), "source": "證交所基本市況報導 mis.twse.com.tw", "fetched_at": tw_stock.now_str()}


WEEKDAYS = "一二三四五六日"


def _session():
    """依證交所官方休市表判斷台股現在的狀態與下次開盤時間。"""
    from datetime import datetime, timedelta
    now = datetime.now(tw_stock.TAIPEI)
    today = tw_stock.is_open(now.strftime("%Y-%m-%d"))
    mins = now.hour * 60 + now.minute
    if today["trading"] and 540 <= mins < 810:
        return {"open": True, "label": "盤中", "reason": today["reason"], "next": "收盤 13:30"}
    if today["trading"] and mins < 540:
        return {"open": False, "label": "盤前", "reason": today["reason"], "next": "今天 09:00 開盤"}
    d = now.date()
    for _ in range(30):   # 往後找下一個交易日（春節封關最長約十天）
        d += timedelta(days=1)
        if tw_stock.is_open(d.isoformat())["trading"]:
            break
    nxt = "下次開盤 %d/%d（%s）09:00" % (d.month, d.day, WEEKDAYS[d.weekday()])
    if today["trading"]:
        return {"open": False, "label": "已收盤", "reason": today["reason"], "next": nxt}
    # 標題只寫「休市」，假日名稱放在下一行，避免長名稱撐破卡片
    why = "" if today["reason"] == "週末" else today["reason"] + " · "
    return {"open": False, "label": "休市", "reason": today["reason"], "next": why + nxt}


async def market(_):
    try:
        return web.json_response(await asyncio.to_thread(_market))
    except Exception as e:  # 網路或資料來源錯誤，交給前端顯示
        return web.json_response({"error": "%s: %s" % (type(e).__name__, e)}, status=502)


HOLIDAY_CAL = "zh-tw.taiwan#holiday@group.v.calendar.google.com"
GAPI = ROOT.parent / "scripts" / "gapi"
_cal_cache = {"at": 0.0, "data": None}


async def _gapi(*args):
    proc = await asyncio.create_subprocess_exec(str(GAPI), *args, stdout=asyncio.subprocess.PIPE,
                                                stderr=asyncio.subprocess.PIPE)
    out, err = await proc.communicate()
    if proc.returncode:
        raise RuntimeError((err or out).decode("utf-8", "replace").strip()[-200:])
    return json.loads(out)


def _event(e, kind):
    start, end = e.get("start") or "", e.get("end") or ""
    return {"id": e.get("id"), "title": e.get("summary") or "（無標題）", "start": start, "end": end,
            "all_day": len(start) == 10, "location": e.get("location") or "", "link": e.get("htmlLink") or "",
            "kind": kind}


async def calendar(_):
    """本月 1 日到今天起 31 天的行程（唯讀）。快取 60 秒，避免每次開面板都打 Google。"""
    import time
    from datetime import datetime, timedelta
    if _cal_cache["data"] and time.time() - _cal_cache["at"] < 60:
        return web.json_response(_cal_cache["data"])
    now = datetime.now(tw_stock.TAIPEI)
    start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    end = (now + timedelta(days=31)).replace(hour=0, minute=0, second=0, microsecond=0)
    rng = ["--start", start.isoformat(), "--end", end.isoformat(), "--max", "100"]
    try:
        mine, hol = await asyncio.gather(_gapi("calendar", "list", *rng),
                                         _gapi("calendar", "list", "--calendar", HOLIDAY_CAL, *rng))
    except Exception as e:  # 授權過期或網路錯誤：回報原因，前端顯示
        return web.json_response({"error": "%s: %s" % (type(e).__name__, e)}, status=502)
    events = [_event(e, "personal") for e in mine] + [_event(e, "holiday") for e in hol]
    events.sort(key=lambda x: (x["start"][:10], not x["all_day"], x["start"]))
    data = {"events": events, "range": [start.date().isoformat(), end.date().isoformat()],
            "source": "Google 日曆（個人主日曆＋台灣的節慶假日）", "fetched_at": tw_stock.now_str()}
    _cal_cache.update(at=time.time(), data=data)
    return web.json_response(data)


MAIL = ROOT.parent / "scripts" / "mail"
_mail_cache = {"at": 0.0, "data": None}


async def _mail(*args):
    proc = await asyncio.create_subprocess_exec(str(MAIL), *args, stdout=asyncio.subprocess.PIPE,
                                                stderr=asyncio.subprocess.PIPE)
    out, err = await proc.communicate()
    try:
        data = json.loads(out)
    except ValueError:
        raise RuntimeError((err or out).decode("utf-8", "replace").strip()[-200:])
    if "error" in data:
        raise RuntimeError(data["error"])
    return data


async def mail_inbox(request):
    """Gmail 主要分頁最新 15 封與未讀數。快取 60 秒；?refresh=1 強制重抓。"""
    import time
    if _mail_cache["data"] and not request.query.get("refresh") and time.time() - _mail_cache["at"] < 60:
        return web.json_response(_mail_cache["data"])
    try:
        data = await _mail("inbox", "--max", "15")
    except Exception as e:  # 授權過期或網路錯誤：回報原因，前端顯示
        return web.json_response({"error": "%s: %s" % (type(e).__name__, e)}, status=502)
    _mail_cache.update(at=time.time(), data=data)
    return web.json_response(data)


async def mail_read(request):
    """讀一封信的全文，並標成已讀（使用者的決定：網頁點開即已讀）。"""
    mid = request.match_info["mid"]
    if not re.fullmatch(r"[0-9A-Za-z]{6,64}", mid):
        return web.json_response({"error": "信件 id 格式不對"}, status=400)
    try:
        data = await _mail("read", mid, "--mark-read")
    except Exception as e:
        return web.json_response({"error": "%s: %s" % (type(e).__name__, e)}, status=502)
    if data.get("marked_read"):
        _mail_cache["at"] = 0.0   # 未讀數變了，下次重抓
    return web.json_response(data)


CRON_DIR = Path.home() / ".hermes" / "profiles" / "michael" / "cron"
DOW = {"*": "每天", "1-5": "平日", "0,6": "週末", "6,0": "週末"}


def _cron_text(job):
    """把常見的 cron 寫法翻成中文；認不得就原樣顯示。"""
    s = job.get("schedule") or {}
    if s.get("kind") == "interval":
        return "每 %s 分鐘" % s.get("minutes")
    parts = (s.get("expr") or "").split()
    if len(parts) == 5 and parts[0].isdigit() and parts[1].isdigit():
        hm = "%02d:%s" % (int(parts[1]), parts[0].zfill(2))
        if parts[2] == "*" and parts[3] == "*":
            if parts[4] in DOW:
                return "%s %s" % (DOW[parts[4]], hm)
            if parts[4].isdigit():
                return "每週%s %s" % (WEEKDAYS[(int(parts[4]) - 1) % 7], hm)
        if parts[2].isdigit() and parts[3].isdigit() and parts[4] == "*":
            return "%s/%s %s" % (parts[3], parts[2], hm)
    return job.get("schedule_display") or "（未知排程）"


def _last_output(job_id):
    """最近一次送出的內容（取 ## Response 段落）。"""
    files = sorted((CRON_DIR / "output" / job_id).glob("*.md"))
    if not files:
        return ""
    text = files[-1].read_text(encoding="utf-8", errors="replace")
    return text.split("## Response", 1)[1].strip() if "## Response" in text else ""


def _reminders():
    jobs = json.loads((CRON_DIR / "jobs.json").read_text(encoding="utf-8")).get("jobs", [])
    out = []
    for j in jobs:
        rep = j.get("repeat") or {}
        out.append({"id": j["id"], "name": j.get("name") or j["id"], "schedule": _cron_text(j),
                    "times": rep.get("times"), "completed": rep.get("completed") or 0,
                    "enabled": bool(j.get("enabled")), "state": j.get("state") or "",
                    "next_run_at": j.get("next_run_at"), "last_run_at": j.get("last_run_at"),
                    "last_status": j.get("last_status"),
                    "last_error": j.get("last_error") or j.get("last_delivery_error") or "",
                    "deliver": j.get("deliver") or "", "last_output": _last_output(j["id"])[:400]})
    active = sorted((r for r in out if r["enabled"] and r["next_run_at"]), key=lambda r: r["next_run_at"])
    done = sorted((r for r in out if r not in active), key=lambda r: r["last_run_at"] or "", reverse=True)[:10]
    return {"active": active, "recent": done, "source": "Hermes 排程（michael profile）", "fetched_at": tw_stock.now_str()}


async def news_headlines(request):
    cat = request.query.get("cat", "all")
    if cat not in ("all", "top", "world", "finance"):
        raise web.HTTPBadRequest(text="unknown cat")
    try:
        return web.json_response(await asyncio.to_thread(news.headlines, cat, 40, request.query.get("images") == "1"))
    except Exception as e:
        return web.json_response({"error": "%s: %s" % (type(e).__name__, e)}, status=502)


async def news_track(_):
    try:
        return web.json_response(await asyncio.to_thread(news.track, 24, 5))
    except Exception as e:
        return web.json_response({"error": "%s: %s" % (type(e).__name__, e)}, status=502)


async def reminders(_):
    """Hermes michael profile 的排程提醒清單（唯讀，不含提示詞內容）。"""
    try:
        return web.json_response(await asyncio.to_thread(_reminders))
    except Exception as e:
        return web.json_response({"error": "%s: %s" % (type(e).__name__, e)}, status=502)


async def calendar_add(request):
    """在個人主日曆新增一個有時段的行程（使用者在網頁表單按「新增」才會呼叫）。"""
    from datetime import datetime
    b = await request.json()
    title = str(b.get("title") or "").strip()[:200]
    location = str(b.get("location") or "").strip()[:200]
    try:
        day = datetime.strptime(str(b.get("date")), "%Y-%m-%d").date()
        start = datetime.strptime(str(b.get("start")), "%H:%M").time()
        end = datetime.strptime(str(b.get("end")), "%H:%M").time()
    except ValueError:
        return web.json_response({"error": "日期或時間格式不對"}, status=400)
    if not title:
        return web.json_response({"error": "請輸入行程名稱"}, status=400)
    if end <= start:
        return web.json_response({"error": "結束時間要晚於開始時間"}, status=400)
    iso = lambda t: datetime.combine(day, t).isoformat(timespec="minutes") + ":00+08:00"
    args = ["calendar", "create", "--summary", title, "--start", iso(start), "--end", iso(end)]
    if location:
        args += ["--location", location]
    try:
        created = await _gapi(*args)
    except Exception as e:
        return web.json_response({"error": "%s: %s" % (type(e).__name__, e)}, status=502)
    _cal_cache.update(at=0.0, data=None)   # 讓面板馬上看到新行程
    return web.json_response({"id": created.get("id"), "title": created.get("summary"), "link": created.get("htmlLink")})


async def stock_search(request):
    q = request.query.get("q", "").strip()
    return web.json_response(await asyncio.to_thread(tw_stock.search, q) if q else {"results": []})


async def watchlist_get(_):
    return web.json_response(read_watchlist())


async def watchlist_put(request):
    codes = [str(c).strip().upper() for c in await request.json() if str(c).strip()][:30]
    DATA.mkdir(exist_ok=True)
    WATCHLIST.write_text(json.dumps(codes, ensure_ascii=False), encoding="utf-8")
    return web.json_response(codes)


def _alerts_view():
    data = pricewatch.load()
    return {"rules": data["rules"], "limits": data["limits"], "index_pct": data["index_pct"],
            "fired_today": pricewatch.fired_today(data), "watchlist": pricewatch.watchlist()}


async def alerts_get(_):
    return web.json_response(await asyncio.to_thread(_alerts_view))


async def alerts_add(request):
    b = await request.json()
    try:
        rule = await asyncio.to_thread(pricewatch.add_rule, str(b.get("stock", "")).strip(), b.get("op"), b.get("price"))
        return web.json_response({"added": rule, **(await asyncio.to_thread(_alerts_view))})
    except (ValueError, TypeError) as e:
        return web.json_response({"error": str(e)}, status=400)


async def alerts_remove(request):
    await asyncio.to_thread(pricewatch.remove_rule, request.match_info["rule_id"])
    return web.json_response(await asyncio.to_thread(_alerts_view))


async def alerts_settings(request):
    b = await request.json()
    try:
        await asyncio.to_thread(pricewatch.set_settings, b.get("limits"), b.get("index_pct", "keep"))
        return web.json_response(await asyncio.to_thread(_alerts_view))
    except (ValueError, TypeError) as e:
        return web.json_response({"error": "門檻需為數字或關閉：%s" % e}, status=400)


@web.middleware
async def no_cache(request, handler):
    # 本機開發：每次都向伺服器確認，避免瀏覽器沿用舊版頁面
    resp = await handler(request)
    if not request.path.startswith("/api/"):
        resp.headers["Cache-Control"] = "no-cache"
    return resp


async def _warm_whisper(app):
    """啟動時就在背景載入語音辨識模型，第一句話不用多等載入時間（約 3 秒）。"""
    def load():
        global _whisper
        if _whisper is None:
            from faster_whisper import WhisperModel
            _whisper = WhisperModel("small", device="cpu", compute_type="int8")
    asyncio.get_running_loop().run_in_executor(None, load)


def make_app():
    app = web.Application(client_max_size=25 * 1024 * 1024, middlewares=[no_cache])
    app.on_startup.append(_warm_whisper)
    app.add_routes([
        web.get("/", index),
        web.get("/m", mobile),
        web.get("/news", news_page),
        web.get("/api/market", market),
        web.get("/api/calendar", calendar),
        web.post("/api/calendar", calendar_add),
        web.get("/api/mail", mail_inbox),
        web.get("/api/mail/{mid}", mail_read),
        web.get("/api/reminders", reminders),
        web.get("/api/news", news_headlines),
        web.get("/api/news/track", news_track),
        web.get("/api/health", health),
        web.post("/api/chat", chat),
        web.post("/api/tts", tts),
        web.post("/api/stt", stt),
        web.get("/api/stocks", stocks),
        web.get("/api/stocks/search", stock_search),
        web.get("/api/watchlist", watchlist_get),
        web.put("/api/watchlist", watchlist_put),
        web.get("/api/alerts", alerts_get),
        web.post("/api/alerts", alerts_add),
        web.delete("/api/alerts/{rule_id}", alerts_remove),
        web.put("/api/alerts/settings", alerts_settings),
        web.static("/static", STATIC),
    ])
    return app


if __name__ == "__main__":
    print("Michael web: http://%s:%d" % (HOST, PORT))
    web.run_app(make_app(), host=HOST, port=PORT, print=None)
