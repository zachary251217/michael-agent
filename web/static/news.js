// Michael 新聞頁：頭條（RSS，附照片）、追蹤主題、請 Michael 整理或深入查證
const $ = s => document.querySelector(s);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const safe = u => /^https?:\/\//.test(u || "") ? u : "#";
const hhmm = iso => iso ? iso.slice(11, 16) : "";
const ext = 'target="_blank" rel="noopener noreferrer"';
const img = i => i.image ? `<div class="img"><img src="${esc(safe(i.image))}" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.parentNode.remove()"></div>` : "";
let cat = "all", items = [], topics = [], busy = false;

async function loadNews() {
  try {
    const d = await (await fetch(`/api/news?cat=${cat}&images=1`)).json();
    if (d.error) throw new Error(d.error);
    items = d.items;
    const withImg = items.filter(i => i.image), noImg = items.filter(i => !i.image);
    const [hero, ...rest] = withImg.length ? withImg : items;
    $("#hero").innerHTML = hero ? `<a class="hero glass" href="${esc(safe(hero.link))}" ${ext}>${img(hero)}
      <div class="txt"><div class="tag">${esc(hero.cat)}<span>${esc(hero.source)} · ${hhmm(hero.time)}</span></div>
      <h2>${esc(hero.title)}</h2><p>${esc(hero.summary)}</p></div></a>` : '<p class="hint">目前沒有頭條。</p>';
    $("#cards").innerHTML = (withImg.length ? rest : []).slice(0, 9).map(i => `<a class="cardn glass" href="${esc(safe(i.link))}" ${ext}>${img(i)}
      <div class="txt"><div class="tag">${esc(i.cat)}<span>${esc(i.source)} · ${hhmm(i.time)}</span></div><h3>${esc(i.title)}</h3><p>${esc(i.summary)}</p></div></a>`).join("");
    const more = [...(withImg.length ? rest.slice(9) : rest), ...noImg].sort((a, b) => b.time.localeCompare(a.time));
    $("#moreTitle").hidden = !more.length;
    $("#more").innerHTML = more.map(i => `<a href="${esc(safe(i.link))}" ${ext}><span class="tm">${hhmm(i.time)}</span>
      <span><span class="t">${esc(i.title)}</span><span class="s"><span class="tag">${esc(i.cat)}</span> ${esc(i.source)}</span></span></a>`).join("");
    $("#meta").textContent = `來源：${d.source}　更新：${d.fetched_at}` + (d.errors.length ? `　（${d.errors.join("、")} 暫時讀不到）` : "");
  } catch (e) { $("#meta").textContent = "讀取頭條失敗：" + e.message; }
}

async function loadTrack() {
  try {
    const d = await (await fetch("/api/news/track")).json();
    if (d.error) throw new Error(d.error);
    topics = d.topics;
    $("#track").innerHTML = topics.map(t => `<div class="topic"><b>${esc(t.topic)}</b>`
      + (t.items.slice(0, 4).map(i => `<a href="${esc(safe(i.link))}" ${ext}>${esc(i.title)}<small>${hhmm(i.time)} · ${esc(i.source)}</small></a>`).join("")
        || '<small>過去 24 小時沒有新消息</small>') + "</div>").join("");
  } catch (e) { $("#track").innerHTML = `<p class="hint">讀取追蹤主題失敗：${esc(e.message)}</p>`; }
}

// 串流呼叫 Michael（同網頁對話的 /api/chat），把回覆即時寫進 out
async function askMichael(text, out, effort) {
  if (busy) return; busy = true;
  document.documentElement.dataset.state = "thinking";
  out.textContent = "Michael 思考中…";
  let reply = "";
  try {
    const r = await fetch("/api/chat", { method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ messages: [{ role: "user", content: text }], effort }) });
    const reader = r.body.getReader(), dec = new TextDecoder();
    let buf = "", event = "";
    while (true) {
      const { value, done } = await reader.read(); if (done) break;
      buf += dec.decode(value, { stream: true });
      let i;
      while ((i = buf.indexOf("\n")) >= 0) {
        const line = buf.slice(0, i).replace(/\r$/, ""); buf = buf.slice(i + 1);
        if (!line) { event = ""; continue; }
        if (line.startsWith("event:")) { event = line.slice(6).trim(); continue; }
        if (!line.startsWith("data:")) continue;
        const data = line.slice(5).trim(); if (data === "[DONE]") continue;
        let j; try { j = JSON.parse(data); } catch (_) { continue; }
        if (event === "error" || j.error) { reply += "⚠️ " + (j.error?.message || j.error); continue; }
        if (event === "hermes.tool.progress") { if (!reply) out.textContent = "Michael 正在使用工具：" + (j.tool || j.name || j.label || "工具"); continue; }
        if (event) continue;
        const delta = j.choices?.[0]?.delta?.content;
        if (delta) { reply += delta; out.textContent = reply; }
      }
    }
  } catch (e) { reply = reply || "⚠️ 連不到 Michael：" + e.message; }
  out.textContent = reply || "（沒有回覆）";
  document.documentElement.dataset.state = "idle";
  busy = false;
}

$("#tabs").addEventListener("click", e => {
  const b = e.target.closest("[data-cat]"); if (!b) return;
  cat = b.dataset.cat;
  document.querySelectorAll(".tab").forEach(x => x.classList.toggle("on", x === b));
  loadNews();
});

$("#btnBrief").onclick = async () => {
  const lines = items.slice(0, 30).map(i => `- [${i.cat}] ${i.title}（${i.source}，${hhmm(i.time)}）${i.summary ? "：" + i.summary : ""}`).join("\n");
  const tracked = topics.map(t => `${t.topic}：` + t.items.slice(0, 3).map(i => i.title).join("；")).join("\n");
  $("#btnBrief").disabled = true;
  await askMichael(`以下是剛從中央社、BBC 中文、經濟日報 RSS 取得的頭條（含摘要），以及追蹤主題（台股與自選股、半導體與 AI、美股與總經）的最新標題。請挑出世界時事、重大新聞與財經最重要的部分，用三句話整理給我，最後一行附資料時間。不要上網搜尋，不要提供買賣建議。\n\n頭條：\n${lines}\n\n追蹤主題：\n${tracked}`, $("#briefOut"), "low");
  $("#btnBrief").disabled = false;
};

$("#btnDeep").onclick = async () => {
  const topic = $("#deepTopic").value.trim(); if (!topic) { $("#deepTopic").focus(); return; }
  const range = $("#deepRange").value;
  $("#btnDeep").disabled = true;
  await askMichael(`請幫我蒐集並驗證「${topic}」${range}的新聞。要求：
1. 用網路搜尋，至少比對 3 個不同且可信的來源。
2. 依重要性列出 3–6 則重點，每則一兩句話。
3. 每則標註驗證狀態：【已證實】多個獨立來源一致、【有出入】來源說法不同、【待確認】只有單一來源或傳聞。
4. 每則附來源名稱、連結與發布時間（台灣時間）。
5. 最後用兩三句話整合：這些消息對我（關注台股）的意義。不要提供買賣建議。`, $("#deepOut"), "high");
  $("#btnDeep").disabled = false;
};

loadNews(); loadTrack();
setInterval(() => { loadNews(); loadTrack(); }, 300000);
