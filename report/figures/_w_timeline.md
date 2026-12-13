```{=html}
<div class="tl" id="tl">
  <div class="tl-track">
    <div class="tl-line"></div>
    <div class="tl-months"></div>
    <div class="tl-dots"></div>
  </div>
  <div class="tl-card"><div class="tl-date"></div><div class="tl-title"></div><div class="tl-x"></div><div class="tl-e"><span>In the email</span><p></p></div></div>
  <div class="tl-hint">Click an event. Teal events are the three we test throughout.</div>
</div>
<script>
(() => {
  const EV = [{"d": "2001-08-14", "date": "Aug 14", "t": "Skilling resigns", "key": true, "x": "CEO Jeffrey Skilling quits after six months in the job, citing personal reasons.", "e": "Barely visible in email: only small shifts in after-hours share and reply time (both p \u2248 0.04).", "p": 13.51}, {"d": "2001-10-16", "date": "Oct 16", "t": "$618M loss disclosed", "key": true, "x": "Enron reports a $618 million third-quarter loss and a $1.2 billion cut to shareholder equity, partly from unwinding the Raptor entities.", "e": "The turning point. Emails per day rose from 368 to 631; the reply rate from 10% to 17%; the median reply time halved.", "p": 56.08}, {"d": "2001-10-23", "date": "Oct 22\u201323", "t": "SEC inquiry; Andersen shreds", "key": false, "x": "Enron discloses that the SEC has opened an inquiry into its partnerships, and Arthur Andersen, Enron's auditor, starts destroying Enron documents.", "e": "Q3's search for \u201cshred or delete documents\u201d finds Enron's own document-preservation notices from these weeks.", "p": 60.81}, {"d": "2001-11-08", "date": "Nov 8", "t": "Restatement", "key": false, "x": "Enron restates four years of earnings, removing about $586 million of profit.", "e": "Email stays high in November, though below its October peak.", "p": 71.62}, {"d": "2001-11-28", "date": "Nov 28", "t": "Dynegy deal collapses", "key": false, "x": "Dynegy walks away from its rescue merger; Enron's credit rating falls to junk.", "e": "Four days before the filing.", "p": 85.14}, {"d": "2001-12-02", "date": "Dec 2", "t": "Bankruptcy", "key": true, "x": "Enron files for Chapter 11, then the largest bankruptcy in US history.", "e": "Work moved into the weekend: the weekend share of email doubled, from 2.8% to 5.9%. Email volume then fell away.", "p": 87.84}], MO = [{"l": "Aug", "p": 4.73}, {"l": "Sep", "p": 25.68}, {"l": "Oct", "p": 45.95}, {"l": "Nov", "p": 66.89}, {"l": "Dec", "p": 87.16}];
  const root = document.getElementById('tl'), dots = root.querySelector('.tl-dots'), mo = root.querySelector('.tl-months');
  MO.forEach(m => { const s = document.createElement('span'); s.style.left = m.p + '%'; s.textContent = m.l; mo.appendChild(s); });
  const show = i => {
    const e = EV[i];
    root.querySelector('.tl-date').textContent = e.date + ', 2001';
    root.querySelector('.tl-title').textContent = e.t;
    root.querySelector('.tl-x').textContent = e.x;
    root.querySelector('.tl-e p').textContent = e.e;
    root.querySelector('.tl-card').classList.toggle('key', e.key);
    dots.querySelectorAll('button').forEach((b, j) => b.classList.toggle('on', j === i));
  };
  EV.forEach((e, i) => {
    const b = document.createElement('button');
    b.className = 'tl-dot' + (e.key ? ' key' : ' low');
    b.style.left = e.p + '%';
    b.innerHTML = '<i></i><span><b>' + e.date + '</b>' + e.t + '</span>';
    b.onclick = () => show(i); b.onmouseenter = () => show(i);
    dots.appendChild(b);
  });
  show(1);
})();
</script>
```
