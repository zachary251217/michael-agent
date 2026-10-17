"""Michael 網頁 MVP 的本機伺服器（只綁 127.0.0.1）。

- /api/chat   轉送到 Hermes API server（/p/michael/v1/chat/completions，串流）
- /api/tts    Edge TTS 合成語音（mp3）
- /api/stt    本機 faster-whisper 語音轉文字
- /api/stocks 台股即時報價（使用專案內 tw-stock skill）
- /api/watchlist 自選股清單（存在 web/data/watchlist.json）

金鑰從 Hermes michael profile 的 .env 讀取，不寫入此儲存庫。
需用 Hermes 的 Python 執行（內含 aiohttp、edge_tts、faster_whisper）。
"""
import asyncio
import importlib.util
import json
import os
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
TTS_VOICE = "zh-TW-YunJheNeural"
STT_PROMPT = "以下是繁體中文的句子。台積電、台股、行事曆、提醒。"
DEFAULT_WATCHLIST = ["2330", "2454", "2317", "0050"]

_spec = importlib.util.spec_from_file_location(
    "tw_stock", ROOT.parent / "skills" / "finance" / "tw-stock" / "scripts" / "tw_stock.py")
tw_stock = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tw_stock)

_whisper = None
_whisper_lock = asyncio.Lock()


def api_key():
    for line in PROFILE_ENV.read_text(encoding="utf-8").splitlines():
        if line.startswith("API_SERVER_KEY="):
            return line.split("=", 1)[1].strip()
    raise RuntimeError("michael profile 的 .env 沒有 API_SERVER_KEY")


async def index(_):
    return web.FileResponse(STATIC / "index.html")


async def chat(request):
    body = await request.json()
    payload = {"model": "hermes-agent", "messages": body.get("messages", []), "stream": True}
    resp = web.StreamResponse(headers={"Content-Type": "text/event-stream", "Cache-Control": "no-cache"})
    await resp.prepare(request)
    timeout = aiohttp.ClientTimeout(total=None, sock_read=600)
    try:
        async with aiohttp.ClientSession(timeout=timeout) as s:
            async with s.post(HERMES_URL, json=payload,
                              headers={"Authorization": "Bearer " + api_key()}) as up:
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


async def tts(request):
    import edge_tts
    text = ((await request.json()).get("text") or "").strip()[:2000]
    if not text:
        raise web.HTTPBadRequest(text="empty text")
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
    return "".join(s.text for s in segs).strip()


async def stt(request):
    audio = await request.read()
    if not audio:
        raise web.HTTPBadRequest(text="empty audio")
    fd, path = tempfile.mkstemp(suffix=".webm")
    with os.fdopen(fd, "wb") as f:
        f.write(audio)
    try:
        async with _whisper_lock:
            text = await asyncio.to_thread(_transcribe, path)
        return web.json_response({"text": text})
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


@web.middleware
async def no_cache(request, handler):
    # 本機開發：每次都向伺服器確認，避免瀏覽器沿用舊版頁面
    resp = await handler(request)
    if not request.path.startswith("/api/"):
        resp.headers["Cache-Control"] = "no-cache"
    return resp


def make_app():
    app = web.Application(client_max_size=25 * 1024 * 1024, middlewares=[no_cache])
    app.add_routes([
        web.get("/", index),
        web.get("/api/health", health),
        web.post("/api/chat", chat),
        web.post("/api/tts", tts),
        web.post("/api/stt", stt),
        web.get("/api/stocks", stocks),
        web.get("/api/stocks/search", stock_search),
        web.get("/api/watchlist", watchlist_get),
        web.put("/api/watchlist", watchlist_put),
        web.static("/static", STATIC),
    ])
    return app


if __name__ == "__main__":
    print("Michael web: http://%s:%d" % (HOST, PORT))
    web.run_app(make_app(), host=HOST, port=PORT, print=None)
