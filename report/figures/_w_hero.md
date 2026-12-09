```{=html}
<div class="hero-stats">
  <div class="hs"><div class="n" data-count="517401">517,401</div><div class="l">raw email files streamed into our S3 data lake</div></div>
  <div class="hs"><div class="n" data-count="255170">255,170</div><div class="l">unique emails after removing the 51% that were copies</div></div>
  <div class="hs"><div class="n" data-count="226504">226,504</div><div class="l">emails embedded as 384-number vectors for search</div></div>
  <div class="hs accent"><div class="n">3</div><div class="l">questions, each zooming in: the company, the people, the words</div></div>
</div>
<script>
(() => {
  const els = document.querySelectorAll('.hero-stats .n[data-count]');
  const run = el => {
    const end = +el.dataset.count, t0 = performance.now(), dur = 1400;
    const step = t => {
      const k = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - k, 3);
      el.textContent = Math.round(end * e).toLocaleString('en-US');
      if (k < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  };
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { run(e.target); io.unobserve(e.target); } }));
  els.forEach(el => io.observe(el));
})();
</script>
```
