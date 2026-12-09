```{=html}
<div class="funnel">
  <div class="fr"><div class="fb" style="--w:100%"><b>517,401</b></div><div class="fl"><b>raw email files</b><span>streamed into the S3 data lake</span></div></div>
  <div class="fs">↓ 262,231 duplicate copies removed (51%)</div>
  <div class="fr"><div class="fb" style="--w:49.3%"><b>255,170</b></div><div class="fl"><b>unique emails</b><span>the clean <code>messages</code> table</span></div></div>
  <div class="fs">↓ 28,666 quoted-only or near-empty emails set aside</div>
  <div class="fr"><div class="fb teal" style="--w:43.8%"><b>226,504</b></div><div class="fl"><b>emails embedded</b><span>for semantic search</span></div></div>
</div>
<script>
(() => {
  const f = document.querySelector('.funnel');
  new IntersectionObserver((es, o) => es.forEach(e => { if (e.isIntersecting) { f.classList.add('go'); o.disconnect(); } }), {threshold: .4}).observe(f);
})();
</script>
```
