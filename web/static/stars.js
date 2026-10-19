// 背景星星：一小點一小點的亮光，各自緩慢閃爍；較亮的幾顆帶柔光。系統設定「減少動態效果」時只畫靜態星星。
(function () {
  const cv = document.getElementById("stars"); if (!cv) return;
  const ctx = cv.getContext("2d"), reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  let stars = [], w = 0, h = 0;
  function size() {
    const r = cv.getBoundingClientRect(), dpr = Math.min(2, devicePixelRatio || 1);
    w = r.width; h = r.height; cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr); ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    stars = Array.from({ length: Math.round(w * h / 3800) }, () => {
      const big = Math.random() < .1;
      return { x: Math.random() * w, y: Math.random() * h, r: big ? 1.1 + Math.random() * .7 : .35 + Math.random() * .6,
               a: .3 + Math.random() * .55, sp: .4 + Math.random() * 1.3, ph: Math.random() * 6.283,
               c: Math.random() < .35 ? "200,222,255" : "255,255,255", big };
    });
  }
  function draw(t) {
    ctx.clearRect(0, 0, w, h);
    for (const s of stars) {
      const tw = reduce ? 1 : .5 + .5 * Math.sin(t / 1000 * s.sp + s.ph);
      ctx.fillStyle = `rgb(${s.c})`;
      ctx.globalAlpha = s.a * (.25 + .75 * tw);
      ctx.beginPath(); ctx.arc(s.x, s.y, s.r, 0, 6.283); ctx.fill();
      if (s.big) { ctx.globalAlpha = s.a * tw * .22; ctx.beginPath(); ctx.arc(s.x, s.y, s.r * 3.2, 0, 6.283); ctx.fill(); }
    }
    if (!reduce) setTimeout(() => requestAnimationFrame(draw), 50);   // 約每秒 20 張，閃爍夠順又省電
  }
  size(); addEventListener("resize", () => { size(); if (reduce) draw(0); });
  requestAnimationFrame(draw);
})();
