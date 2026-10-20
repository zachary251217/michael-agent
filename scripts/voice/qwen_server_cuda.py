"""Michael 專屬聲音服務（Acer／Linux＋NVIDIA 版）：官方 qwen-tts 套件（PyTorch CUDA），介面與 Mac 的 qwen_server.py 相同。

127.0.0.1:8710，POST /tts（UTF-8 文字）→ audio/wav；GET /health → {"ok": true}。
參考錄音在 ~/michael-voice/ref/ref-all.wav 與 ref-all.txt；聲音特徵在啟動時算一次（create_voice_clone_prompt）重複使用。
模型用環境變數 MICHAEL_VOICE_MODEL 指定，預設 Qwen/Qwen3-TTS-12Hz-1.7B-Base；顯卡記憶體小於 8 GB 時建議改 0.6B。
GTX（Turing 以前）不支援 bfloat16，所以自動改用 float16。**尚未在 Acer 實測**，安裝步驟見 docs/acer-migration.md。
"""
import io
import json
import os
import threading
import time
import wave
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import numpy as np
import torch
from qwen_tts import Qwen3TTSModel

MV = os.path.expanduser("~/michael-voice")
HOST, PORT = "127.0.0.1", int(os.environ.get("MICHAEL_VOICE_PORT", "8710"))
MODEL_ID = os.environ.get("MICHAEL_VOICE_MODEL", "Qwen/Qwen3-TTS-12Hz-1.7B-Base")
MAX_CHARS = 600

t0 = time.time()
dtype = torch.bfloat16 if torch.cuda.is_available() and torch.cuda.is_bf16_supported() else torch.float16
MODEL = Qwen3TTSModel.from_pretrained(MODEL_ID, device_map="cuda:0" if torch.cuda.is_available() else "cpu", dtype=dtype)
REF_TEXT = open(MV + "/ref/ref-all.txt", encoding="utf-8").read().strip()
PROMPT = MODEL.create_voice_clone_prompt(ref_audio=MV + "/ref/ref-all.wav", ref_text=REF_TEXT, x_vector_only_mode=False)
LOCK = threading.Lock()
print("模型 %s（%s）載入 %.1f 秒" % (MODEL_ID, dtype, time.time() - t0), flush=True)


def synth(text):
    with LOCK:
        t = time.time()
        wavs, sr = MODEL.generate_voice_clone(text=text, language="Chinese", voice_clone_prompt=PROMPT)
        audio = np.asarray(wavs[0], dtype=np.float32)
        print("合成 %d 字：%.1f 秒產生 %.1f 秒語音" % (len(text), time.time() - t, len(audio) / sr), flush=True)
    pcm = (np.clip(audio, -1, 1) * 32767).astype("<i2").tobytes()
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm)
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
            return self._send(200, json.dumps({"ok": True, "model": MODEL_ID}).encode(), "application/json")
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
