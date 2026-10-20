"""Michael 專屬聲音服務：Qwen3-TTS 1.7B（MLX）用使用者的參考錄音合成語音，只綁 127.0.0.1:8710。

用 ~/michael-voice/qwen/.venv 的 Python 執行（scripts/install-voice.sh 會裝成 LaunchAgent）。
模型、參考錄音都在 ~/michael-voice（儲存庫外）：ref/ref-all.wav 與逐字稿 ref/ref-all.txt。
POST /tts（內文為要念的文字，UTF-8）→ audio/wav；GET /health → {"ok": true}。
一次只合成一句（模型不能同時跑），其他請求排隊；網頁與 Hermes 在失敗或逾時時會退回 Edge 語音。
"""
import glob
import io
import json
import os
import threading
import time
import wave
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import numpy as np
from mlx_audio.tts.utils import load_model
from mlx_audio.utils import load_audio

MV = os.path.expanduser("~/michael-voice")
HOST, PORT = "127.0.0.1", int(os.environ.get("MICHAEL_VOICE_PORT", "8710"))
MAX_CHARS = 600

t0 = time.time()
MODEL = load_model(glob.glob(MV + "/hf/hub/models--mlx-community--Qwen3-TTS-12Hz-1.7B-Base-8bit/snapshots/*")[0])
REF = load_audio(MV + "/ref/ref-all.wav", sample_rate=MODEL.sample_rate)
REF_TEXT = open(MV + "/ref/ref-all.txt", encoding="utf-8").read().strip()
LOCK = threading.Lock()
print("模型載入 %.1f 秒" % (time.time() - t0), flush=True)


def synth(text):
    with LOCK:
        t = time.time()
        audio = np.concatenate([np.array(r.audio) for r in MODEL.generate(text=text, ref_audio=REF, ref_text=REF_TEXT, lang_code="zh")])
        print("合成 %d 字：%.1f 秒產生 %.1f 秒語音" % (len(text), time.time() - t, len(audio) / MODEL.sample_rate), flush=True)
    pcm = (np.clip(audio, -1, 1) * 32767).astype("<i2").tobytes()
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(MODEL.sample_rate); w.writeframes(pcm)
    return buf.getvalue()


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/health":
            return self._send(200, json.dumps({"ok": True}).encode(), "application/json")
        self._send(404, b"not found", "text/plain")

    def do_POST(self):
        if self.path != "/tts":
            return self._send(404, b"not found", "text/plain")
        raw = self.rfile.read(int(self.headers.get("Content-Length") or 0)).decode("utf-8", "replace")
        if raw.startswith("{"):
            try:
                raw = json.loads(raw).get("text", "")
            except ValueError:
                pass
        text = raw.strip()[:MAX_CHARS]
        if not text:
            return self._send(400, b"empty text", "text/plain")
        try:
            self._send(200, synth(text), "audio/wav")
        except Exception as e:  # 合成失敗：回 500，呼叫端會改用 Edge
            print("合成失敗：%s: %s" % (type(e).__name__, e), flush=True)
            self._send(500, str(e).encode()[:300], "text/plain")

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
