```{=html}
<div class="evx" id="evx">
  <div class="evx-tabs"></div>
  <div class="evx-grid"></div>
  <div class="evx-note">30 days before vs. 30 days after. <span class="sigdot"></span> significant (chi-square for shares, Mann-Whitney for reply times); counts are descriptive and not tested.</div>
</div>
<script>
(() => {
  const D = [{"n": "Skilling resigns", "d": "Aug 14", "rows": [{"l": "Emails per day", "b": "192", "a": "192", "bv": 191.533, "av": 191.867, "ch": 0.17438248239206988, "p": null, "sig": false}, {"l": "Reply rate", "b": "5.9%", "a": "5.2%", "bv": 5.941, "av": 5.204, "ch": -12.405318969870393, "p": "p = 0.165", "sig": false}, {"l": "Median hours to reply", "b": "1.69 h", "a": "2.81 h", "bv": 1.693, "av": 2.814, "ch": 66.21382161842882, "p": "p = 0.045", "sig": true}, {"l": "Weekend share", "b": "2.5%", "a": "2.2%", "bv": 2.514, "av": 2.152, "ch": -14.399363564041357, "p": "p = 0.249", "sig": false}, {"l": "After-hours share", "b": "13.5%", "a": "15.0%", "bv": 13.544, "av": 14.957, "ch": 10.432663910218547, "p": "p = 0.043", "sig": true}, {"l": "Two-way ties", "b": "0.114", "a": "0.111", "bv": 0.114, "av": 0.111, "ch": -2.6315789473684235, "p": null, "sig": false}, {"l": "People in network", "b": "4,400", "a": "4,420", "bv": 4400.0, "av": 4420.0, "ch": 0.45454545454545453, "p": null, "sig": false}]}, {"n": "$618M loss disclosed", "d": "Oct 16", "rows": [{"l": "Emails per day", "b": "368", "a": "631", "bv": 368.167, "av": 631.1, "ch": 71.41677553936123, "p": null, "sig": false}, {"l": "Reply rate", "b": "10.3%", "a": "16.6%", "bv": 10.26, "av": 16.595, "ch": 61.744639376218316, "p": "p < 0.001", "sig": true}, {"l": "Median hours to reply", "b": "1.34 h", "a": "0.70 h", "bv": 1.345, "av": 0.703, "ch": -47.732342007434944, "p": "p < 0.001", "sig": true}, {"l": "Weekend share", "b": "3.0%", "a": "2.8%", "bv": 2.954, "av": 2.825, "ch": -4.366960054163846, "p": "p = 0.546", "sig": false}, {"l": "After-hours share", "b": "13.4%", "a": "13.8%", "bv": 13.402, "av": 13.795, "ch": 2.9323981495299263, "p": "p = 0.353", "sig": false}, {"l": "Two-way ties", "b": "0.155", "a": "0.198", "bv": 0.155, "av": 0.198, "ch": 27.74193548387097, "p": null, "sig": false}, {"l": "People in network", "b": "6,703", "a": "6,789", "bv": 6703.0, "av": 6789.0, "ch": 1.2830076085334925, "p": null, "sig": false}]}, {"n": "Bankruptcy", "d": "Dec 2", "rows": [{"l": "Emails per day", "b": "472", "a": "190", "bv": 472.3, "av": 189.933, "ch": -59.785517679441035, "p": null, "sig": false}, {"l": "Reply rate", "b": "15.0%", "a": "11.9%", "bv": 14.998, "av": 11.915, "ch": -20.556074143219096, "p": "p < 0.001", "sig": true}, {"l": "Median hours to reply", "b": "0.61 h", "a": "0.82 h", "bv": 0.606, "av": 0.821, "ch": 35.478547854785475, "p": "p = 0.004", "sig": true}, {"l": "Weekend share", "b": "2.8%", "a": "5.9%", "bv": 2.798, "av": 5.887, "ch": 110.4002859185132, "p": "p < 0.001", "sig": true}, {"l": "After-hours share", "b": "12.4%", "a": "13.9%", "bv": 12.424, "av": 13.86, "ch": 11.558274307791372, "p": "p = 0.007", "sig": true}, {"l": "Two-way ties", "b": "0.187", "a": "0.192", "bv": 0.187, "av": 0.192, "ch": 2.6737967914438525, "p": null, "sig": false}, {"l": "People in network", "b": "6,390", "a": "3,246", "bv": 6390.0, "av": 3246.0, "ch": -49.2018779342723, "p": null, "sig": false}]}];
  const root = document.getElementById('evx'), tabs = root.querySelector('.evx-tabs'), grid = root.querySelector('.evx-grid');
  const show = i => {
    tabs.querySelectorAll('button').forEach((b, j) => b.classList.toggle('on', i === j));
    grid.innerHTML = D[i].rows.map(r => {
      const mx = Math.max(r.bv, r.av) || 1, up = r.ch >= 0;
      return `<div class="evc ${r.sig ? 'sig' : ''}">
        <div class="evl">${r.l}</div>
        <div class="evn"><span class="b">${r.b}</span><span class="ar">→</span><span class="a">${r.a}</span></div>
        <div class="evbars"><i style="width:${r.bv / mx * 100}%"></i><i class="af" style="width:${r.av / mx * 100}%"></i></div>
        <div class="evm"><span class="${up ? 'up' : 'dn'}">${up ? '▲' : '▼'} ${Math.abs(r.ch).toFixed(0)}%</span><span>${r.p || 'not tested'}</span></div>
      </div>`; }).join('');
  };
  D.forEach((e, i) => { const b = document.createElement('button'); b.innerHTML = `<small>${e.d}</small>${e.n}`; b.onclick = () => show(i); tabs.appendChild(b); });
  show(1);
})();
</script>
```
