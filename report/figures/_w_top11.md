```{=html}
<div class="top11" id="top11">
  <div class="t11-row"></div>
  <div class="t11-tip">Hover a person. Non-POIs are shown by role only.</div>
</div>
<script>
(() => {
  const P = [{"r": 1, "poi": false, "name": "", "who": "Employee", "sent": 64, "s": 0.985}, {"r": 2, "poi": true, "name": "Kenneth Lay", "who": "Kenneth Lay \u00b7 POI, convicted", "sent": 60, "s": 0.973}, {"r": 3, "poi": false, "name": "", "who": "Employee", "sent": 41, "s": 0.971}, {"r": 4, "poi": false, "name": "", "who": "Employee, mailbox owner", "sent": 20, "s": 0.967}, {"r": 5, "poi": false, "name": "", "who": "Employee, mailbox owner", "sent": 1560, "s": 0.936}, {"r": 6, "poi": false, "name": "", "who": "Employee", "sent": 55, "s": 0.922}, {"r": 7, "poi": false, "name": "", "who": "Employee, mailbox owner", "sent": 787, "s": 0.921}, {"r": 8, "poi": false, "name": "", "who": "Employee", "sent": 36, "s": 0.915}, {"r": 9, "poi": false, "name": "", "who": "Employee", "sent": 40, "s": 0.892}, {"r": 10, "poi": true, "name": "Timothy Belden", "who": "Timothy Belden \u00b7 POI, convicted", "sent": 257, "s": 0.885}, {"r": 11, "poi": false, "name": "", "who": "Employee", "sent": 179, "s": 0.881}];
  const root = document.getElementById('top11'), row = root.querySelector('.t11-row'), tip = root.querySelector('.t11-tip');
  P.forEach(p => {
    const d = document.createElement('div'); d.className = 'pp' + (p.poi ? ' poi' : '');
    d.innerHTML = `<div class="hd"></div><div class="bd"></div><div class="rk">#${p.r}</div><div class="nm">${p.name}</div>`;
    d.onmouseenter = () => { tip.innerHTML = `<b>#${p.r}</b> · ${p.who} · model score ${p.s.toFixed(3)} · ${p.sent.toLocaleString()} emails sent`; row.querySelectorAll('.pp').forEach(x => x.classList.remove('on')); d.classList.add('on'); };
    row.appendChild(d);
  });
})();
</script>
```
