// 行星環繞：功能小球沿著傾斜橢圓軌道繞主光球公轉（只在待命時）。
// 位於後半圈時縮小變暗、被主光球遮住；前半圈時放大變亮、蓋在主光球前面。
// 進入思考／說話時，各行星沿自己的軌道快速移到主星左右兩側定位；回到待命再從原地繼續公轉。
// 待命時滑鼠進入軌道區會減速，停在行星上則停止並放大；手機按住時暫停。
function initOrbits(wrap, { rings, tilt = -10, touch = false, onPick }) {
  const NS = "http://www.w3.org/2000/svg";
  const back = document.createElementNS(NS, "svg"), front = document.createElementNS(NS, "svg");
  back.setAttribute("class", "orbits back"); front.setAttribute("class", "orbits front");
  wrap.prepend(back); wrap.append(front);
  const ct = Math.cos(tilt * Math.PI / 180), st = Math.sin(tilt * Math.PI / 180);
  // 定位角度：每條軌道一顆到左側、一顆到右側；內、中、外圈錯開，排成弧形
  const DOCK = [[Math.PI, 0], [Math.PI + .9, -.9], [Math.PI - .75, .75]];
  const planets = [];
  rings.forEach((r, ri) => {
    r.back = document.createElementNS(NS, "path"); r.front = document.createElementNS(NS, "path");
    back.append(r.back); front.append(r.front);
    r.planets.forEach(([name, glyph, angle, soon, sheet], pi) => {
      const el = document.createElement("div");
      el.className = "planet" + (soon ? " soon" : "");
      el.innerHTML = `<button type="button" aria-label="${name}"><span class="pball">${glyph}</span><span class="plabel">${name}</span>${soon ? '<span class="psoon">待接通</span>' : ""}</button>`;
      wrap.append(el);
      const btn = el.querySelector("button");
      btn.addEventListener("mouseenter", () => { hovering = true; });
      btn.addEventListener("mouseleave", () => { hovering = false; });
      btn.addEventListener("pointerdown", () => btn.classList.add("hot"));
      ["pointerup", "pointerleave", "pointercancel"].forEach(e => btn.addEventListener(e, () => setTimeout(() => btn.classList.remove("hot"), 200)));
      btn.onclick = () => onPick && onPick(name, !!sheet);
      planets.push({ el, ring: r, angle, dock: DOCK[ri % DOCK.length][pi % 2], move: null, e: 0 });
    });
  });

  let W = 0, inside = false, hovering = false, held = false, holdT, speed = 1, docked = false;
  const pt = (r, th) => { const x0 = r.a * W * Math.cos(th), y0 = r.b * W * Math.sin(th); return [x0 * ct - y0 * st, x0 * st + y0 * ct]; };
  function drawRings() {
    W = wrap.clientWidth;
    [back, front].forEach(s => s.setAttribute("viewBox", `${-W / 2} ${-W / 2} ${W} ${W}`));
    rings.forEach(r => {
      const half = from => { let d = ""; for (let i = 0; i <= 48; i++) { const [x, y] = pt(r, from + Math.PI * i / 48); d += (i ? "L" : "M") + x.toFixed(1) + " " + y.toFixed(1); } return d; };
      r.back.setAttribute("d", half(Math.PI)); r.front.setAttribute("d", half(0));
    });
  }
  drawRings();
  new ResizeObserver(drawRings).observe(wrap);
  wrap.addEventListener("mouseenter", () => { inside = true; });
  wrap.addEventListener("mouseleave", () => { inside = false; });
  if (touch) {
    wrap.addEventListener("pointerdown", () => { held = true; clearTimeout(holdT); });
    ["pointerup", "pointercancel"].forEach(e => wrap.addEventListener(e, () => { clearTimeout(holdT); holdT = setTimeout(() => { held = false; }, 1500); }));
  }
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const ease = k => k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
  const wrapPI = a => { a = (a + Math.PI) % (2 * Math.PI); return (a < 0 ? a + 2 * Math.PI : a) - Math.PI; };
  let last = performance.now();
  function frame(now) {
    const dt = Math.min(.05, (now - last) / 1000); last = now;
    const want = (document.documentElement.dataset.state || "idle") !== "idle";
    if (want !== docked) {
      docked = want;
      planets.forEach(p => {
        if (docked) {   // 沿軌道走最短的一段弧到定位點
          const delta = wrapPI(p.dock - p.angle);
          p.move = { from: p.angle, to: p.angle + delta, t0: now, dur: still ? 0 : 420 + 230 * Math.abs(delta) };
        } else { p.move = null; }
      });
      if (!docked) speed = 0;   // 回到待命：從定位點緩緩加速恢復公轉
    }
    const target = still || hovering || held ? 0 : (inside ? .3 : 1);
    speed += (target - speed) * .06;
    planets.forEach(p => {
      if (docked) {
        const k = p.move.dur ? Math.min(1, (now - p.move.t0) / p.move.dur) : 1;
        p.e = ease(k);
        p.angle = p.move.from + (p.move.to - p.move.from) * p.e;
      } else {
        p.e += (0 - p.e) * .05;
        p.angle += dt * speed * p.ring.speed;
      }
      const [x, y] = pt(p.ring, p.angle);
      const d0 = (Math.sin(p.angle) + 1) / 2;          // 0 = 最遠（後方）, 1 = 最近（前方）
      const d = d0 + (1 - d0) * p.e;                   // 定位後一律清楚、在前景
      p.el.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px)`;
      p.el.style.setProperty("--s", (.72 + .38 * d).toFixed(3));
      p.el.style.setProperty("--o", (.45 + .55 * d).toFixed(3));
      p.el.classList.toggle("front", Math.sin(p.angle) > 0 || p.e > .5);
    });
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
}
