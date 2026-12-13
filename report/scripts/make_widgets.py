"""Build the report's interactive HTML pieces (web page only; the PDF uses static figures).

Each widget is a self-contained HTML fragment with its data embedded as JSON and a small
vanilla-JavaScript controller, written to report/figures/_w_*.md for Quarto to include.

Run from the repo root after extract_data.py:
    python report/scripts/make_widgets.py
"""
import html
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "report" / "data"
FIGS = ROOT / "report" / "figures"


def write(name, body):
    (FIGS / f"_w_{name}.md").write_text("```{=html}\n" + body.strip() + "\n```\n")
    print("wrote", name)


def esc(x):
    return html.escape(str(x))


# ------------------------------------------------------------------ hero numbers (count up on load)
write("hero", """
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
""")

# ------------------------------------------------------------------ three zoom levels
write("zoom", """
<div class="zoom3">
  <a class="zc" href="#sec-when"><div class="zt">01 · When</div><div class="zh">The company</div>
    <div class="zq">How did the communication network and workload change as Enron fell apart?</div>
    <div class="zm">Monthly network · workload · before/after tests</div></a>
  <a class="zc" href="#sec-who"><div class="zt">02 · Who</div><div class="zh">The people</div>
    <div class="zq">Did the 28 persons of interest (POIs) communicate differently from everyone else?</div>
    <div class="zm">21 features per person · effect sizes · a classifier</div></a>
  <a class="zc" href="#sec-what"><div class="zt">03 · What</div><div class="zh">The words</div>
    <div class="zq">Can we find the emails that mattered by searching for their meaning?</div>
    <div class="zm">226,504 embeddings · FAISS · plain-English search</div></a>
</div>
""")

# ------------------------------------------------------------------ 2001 timeline (click an event)
ev = pd.read_csv(DATA / "event_tests.csv")
def evv(e, m):
    r = ev[(ev.event == e) & (ev.metric == m)].iloc[0]
    return r["30 days before"], r["30 days after"]
b, a = evv("Earnings restatement", "emails per day")
rb, ra = evv("Earnings restatement", "reply rate (%)")
wb, wa = evv("Bankruptcy filing", "weekend share (%)")
TL = [
    dict(d="2001-08-14", date="Aug 14", t="Skilling resigns", key=True,
         x="CEO Jeffrey Skilling quits after six months in the job, citing personal reasons.",
         e="Barely visible in email: only small shifts in after-hours share and reply time (both p ≈ 0.04)."),
    dict(d="2001-10-16", date="Oct 16", t="$618M loss disclosed", key=True,
         x="Enron reports a $618 million third-quarter loss and a $1.2 billion cut to shareholder equity, partly from unwinding the Raptor entities.",
         e=f"The turning point. Emails per day rose from {b:.0f} to {a:.0f}; the reply rate from {rb:.0f}% to {ra:.0f}%; the median reply time halved."),
    dict(d="2001-10-23", date="Oct 22–23", t="SEC inquiry; Andersen shreds", key=False,
         x="Enron discloses that the SEC has opened an inquiry into its partnerships, and Arthur Andersen, Enron's auditor, starts destroying Enron documents.",
         e="Q3's search for “shred or delete documents” finds Enron's own document-preservation notices from these weeks."),
    dict(d="2001-11-08", date="Nov 8", t="Restatement", key=False,
         x="Enron restates four years of earnings, removing about $586 million of profit.", e="Email stays high in November, though below its October peak."),
    dict(d="2001-11-28", date="Nov 28", t="Dynegy deal collapses", key=False,
         x="Dynegy walks away from its rescue merger; Enron's credit rating falls to junk.", e="Four days before the filing."),
    dict(d="2001-12-02", date="Dec 2", t="Bankruptcy", key=True,
         x="Enron files for Chapter 11, then the largest bankruptcy in US history.",
         e=f"Work moved into the weekend: the weekend share of email doubled, from {wb:.1f}% to {wa:.1f}%. Email volume then fell away."),
]
t0, t1 = pd.Timestamp("2001-07-25"), pd.Timestamp("2001-12-20")
for e in TL:
    e["p"] = round((pd.Timestamp(e["d"]) - t0) / (t1 - t0) * 100, 2)
months = [dict(l=pd.Timestamp(f"2001-{m:02d}-01").strftime("%b"), p=round((pd.Timestamp(f"2001-{m:02d}-01") - t0) / (t1 - t0) * 100, 2)) for m in range(8, 13)]
write("timeline", f"""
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
(() => {{
  const EV = {json.dumps(TL)}, MO = {json.dumps(months)};
  const root = document.getElementById('tl'), dots = root.querySelector('.tl-dots'), mo = root.querySelector('.tl-months');
  MO.forEach(m => {{ const s = document.createElement('span'); s.style.left = m.p + '%'; s.textContent = m.l; mo.appendChild(s); }});
  const show = i => {{
    const e = EV[i];
    root.querySelector('.tl-date').textContent = e.date + ', 2001';
    root.querySelector('.tl-title').textContent = e.t;
    root.querySelector('.tl-x').textContent = e.x;
    root.querySelector('.tl-e p').textContent = e.e;
    root.querySelector('.tl-card').classList.toggle('key', e.key);
    dots.querySelectorAll('button').forEach((b, j) => b.classList.toggle('on', j === i));
  }};
  EV.forEach((e, i) => {{
    const b = document.createElement('button');
    b.className = 'tl-dot' + (e.key ? ' key' : ' low');
    b.style.left = e.p + '%';
    b.innerHTML = '<i></i><span><b>' + e.date + '</b>' + e.t + '</span>';
    b.onclick = () => show(i); b.onmouseenter = () => show(i);
    dots.appendChild(b);
  }});
  show(1);
}})();
</script>
""")

# ------------------------------------------------------------------ data funnel (bars grow on scroll)
write("funnel", """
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
""")

# ------------------------------------------------------------------ pipeline diagram (SVG, hover for details)
P = dict(navy="#1F2A4A", blue="#3F5492", teal="#5BC4B4", soft="#7383B6", lav="#DCDDEB", tint="#F0F2F8")
def node(x, y, w, h, title, sub, fill, fg, tip):
    return (f'<g class="pn"><title>{esc(tip)}</title><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}"/>'
            f'<text x="{x+w/2}" y="{y+h/2-3}" text-anchor="middle" fill="{fg}" font-weight="700" font-size="17">{esc(title)}</text>'
            f'<text x="{x+w/2}" y="{y+h/2+15}" text-anchor="middle" fill="{fg}" font-size="13.5" opacity=".9">{esc(sub)}</text></g>')
svg = [f'<svg viewBox="0 0 980 300" class="pipe" role="img" aria-label="Pipeline from the CMU corpus to an S3 data lake, a clean table, three Spark jobs and the three questions">',
       f'<defs><marker id="pa" markerUnits="userSpaceOnUse" markerWidth="10" markerHeight="10" refX="9" refY="5" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{P["soft"]}"/></marker></defs>']
cy = 150
svg.append(node(0, cy - 36, 140, 72, "CMU corpus", "517,401 files", P["tint"], P["navy"], "The May 2015 CMU release: 150 mailboxes as one tarball"))
svg.append(node(172, cy - 36, 140, 72, "S3 data lake", "raw Parquet", P["soft"], "white", "ingest_enron.py streams the tarball into s3://dsan6000-enron-lake-n2h as 21 Parquet files"))
svg.append(node(344, cy - 36, 176, 72, "Clean table", "255,170 unique emails", P["teal"], "white", "enron_eda.ipynb parses, dedupes on an MD5 of sender, date, subject and body, and writes messages/ to the S3 data mart"))
for x0, x1 in [(140, 170), (312, 342)]:
    svg.append(f'<line x1="{x0}" y1="{cy}" x2="{x1}" y2="{cy}" stroke="{P["soft"]}" stroke-width="2" marker-end="url(#pa)"/>')
jobs = [(42, "Spark: network", "monthly edges & workload", "Q1 · When", "enron_network_monthly.ipynb: 399,942 monthly edges, PageRank, Louvain, workload"),
        (150, "Spark: people", "replies & per-person features", "Q2 · Who", "enron_poi.ipynb: 199,698 email–recipient reply pairs and 1,103 people with 21 features"),
        (258, "Spark: embed", "226,504 vectors → FAISS", "Q3 · What", "embed_emails.py: 64 partitions, all-MiniLM-L6-v2, 384 numbers per email; FAISS index saved to S3")]
for y, t, s, q, tip in jobs:
    svg.append(f'<path d="M522,{cy} C565,{cy} 560,{y} 600,{y}" fill="none" stroke="{P["soft"]}" stroke-width="2" marker-end="url(#pa)"/>')
    svg.append(node(602, y - 38, 240, 76, t, s, P["lav"], P["navy"], tip))
    svg.append(f'<line x1="842" y1="{y}" x2="866" y2="{y}" stroke="{P["soft"]}" stroke-width="2" marker-end="url(#pa)"/>')
    svg.append(f'<g class="pn"><rect x="868" y="{y-28}" width="112" height="56" rx="10" fill="{P["navy"]}"/>'
               f'<text x="924" y="{y+6}" text-anchor="middle" fill="white" font-weight="700" font-size="16">{esc(q)}</text></g>')
svg.append("</svg>")
write("pipeline", '<div class="pipe-wrap">' + "".join(svg) + '<div class="pipe-hint">Hover a box for the script and table behind it.</div></div>')

# ------------------------------------------------------------------ before/after explorer for the three events
EVN = [("Skilling resigns", "Skilling resigns", "Aug 14"), ("Earnings restatement", "$618M loss disclosed", "Oct 16"),
       ("Bankruptcy filing", "Bankruptcy", "Dec 2")]
MET = [("emails per day", "Emails per day", "{:.0f}", ""), ("reply rate (%)", "Reply rate", "{:.1f}", "%"),
       ("median reply hours", "Median hours to reply", "{:.2f}", " h"), ("weekend share (%)", "Weekend share", "{:.1f}", "%"),
       ("after-hours share (%)", "After-hours share", "{:.1f}", "%"), ("reciprocity", "Two-way ties", "{:.3f}", ""),
       ("people in network", "People in network", "{:,.0f}", "")]
payload = []
for key, name, date in EVN:
    rows = []
    for m, label, fmt, unit in MET:
        r = ev[(ev.event == key) & (ev.metric == m)].iloc[0]
        bf, af, p = r["30 days before"], r["30 days after"], r.p
        rows.append(dict(l=label, b=fmt.format(bf) + unit, a=fmt.format(af) + unit, bv=bf, av=af,
                         ch=(af - bf) / bf * 100 if bf else 0,
                         p=None if pd.isna(p) else ("p < 0.001" if p < 0.001 else f"p = {p:.3f}"),
                         sig=bool((not pd.isna(p)) and p < 0.05)))
    payload.append(dict(n=name, d=date, rows=rows))
write("events", f"""
<div class="evx" id="evx">
  <div class="evx-tabs"></div>
  <div class="evx-grid"></div>
  <div class="evx-note">30 days before vs. 30 days after. <span class="sigdot"></span> significant (chi-square for shares, Mann-Whitney for reply times); counts are descriptive and not tested.</div>
</div>
<script>
(() => {{
  const D = {json.dumps(payload)};
  const root = document.getElementById('evx'), tabs = root.querySelector('.evx-tabs'), grid = root.querySelector('.evx-grid');
  const show = i => {{
    tabs.querySelectorAll('button').forEach((b, j) => b.classList.toggle('on', i === j));
    grid.innerHTML = D[i].rows.map(r => {{
      const mx = Math.max(r.bv, r.av) || 1, up = r.ch >= 0;
      return `<div class="evc ${{r.sig ? 'sig' : ''}}">
        <div class="evl">${{r.l}}</div>
        <div class="evn"><span class="b">${{r.b}}</span><span class="ar">→</span><span class="a">${{r.a}}</span></div>
        <div class="evbars"><i style="width:${{r.bv / mx * 100}}%"></i><i class="af" style="width:${{r.av / mx * 100}}%"></i></div>
        <div class="evm"><span class="${{up ? 'up' : 'dn'}}">${{up ? '▲' : '▼'}} ${{Math.abs(r.ch).toFixed(0)}}%</span><span>${{r.p || 'not tested'}}</span></div>
      </div>`; }}).join('');
  }};
  D.forEach((e, i) => {{ const b = document.createElement('button'); b.innerHTML = `<small>${{e.d}}</small>${{e.n}}`; b.onclick = () => show(i); tabs.appendChild(b); }});
  show(1);
}})();
</script>
""")

# ------------------------------------------------------------------ the model's top 11 (people row)
rk = pd.read_csv(DATA / "poi_ranking.csv").head(11)
ppl = []
for i, r in enumerate(rk.itertuples(), start=1):
    who = f"{r.person} · POI, {r.verdict}" if r.is_poi else ("Employee, mailbox owner" if r.is_owner else "Employee")
    ppl.append(dict(r=i, poi=bool(r.is_poi), name=r.person if r.is_poi else "", who=who, sent=int(r.emails_sent), s=round(float(r.score), 3)))
write("top11", f"""
<div class="top11" id="top11">
  <div class="t11-row"></div>
  <div class="t11-tip">Hover a person. Non-POIs are shown by role only.</div>
</div>
<script>
(() => {{
  const P = {json.dumps(ppl)};
  const root = document.getElementById('top11'), row = root.querySelector('.t11-row'), tip = root.querySelector('.t11-tip');
  P.forEach(p => {{
    const d = document.createElement('div'); d.className = 'pp' + (p.poi ? ' poi' : '');
    d.innerHTML = `<div class="hd"></div><div class="bd"></div><div class="rk">#${{p.r}}</div><div class="nm">${{p.name}}</div>`;
    d.onmouseenter = () => {{ tip.innerHTML = `<b>#${{p.r}}</b> · ${{p.who}} · model score ${{p.s.toFixed(3)}} · ${{p.sent.toLocaleString()}} emails sent`; row.querySelectorAll('.pp').forEach(x => x.classList.remove('on')); d.classList.add('on'); }};
    row.appendChild(d);
  }});
}})();
</script>
""")

# ------------------------------------------------------------------ search steps
steps = [("Clean", "Spark cuts quoted replies, forwards and near-empty emails"),
         ("Embed", "all-MiniLM-L6-v2 turns each of 226,504 emails into 384 numbers, 64 partitions"),
         ("Index", "FAISS exact cosine index, saved to S3"),
         ("Search", "a plain-English question is embedded the same way and matched in well under a second"),
         ("Review", "a person reads each hit, its thread and its replies")]
cells = "".join(f'<div class="st{" t" if k in (1, 3) else ""}"><div class="c">{k + 1}</div><div class="h">{h}</div><div class="x">{x}</div></div>'
                for k, (h, x) in enumerate(steps))
write("steps", f'<div class="steps5"><div class="line"></div>{cells}</div>'
               '<div class="steps-note"><b>Steps 1–2 run once in Spark.</b> Steps 3–5 answer each question in well under a second.</div>')

# ------------------------------------------------------------------ search explorer
res = pd.read_csv(DATA / "search_results.csv")
for c in ("subject", "snippet"):
    res[c] = (res[c].fillna("").str.replace(r"(\\r\\n|\\t|[\r\n\t])+", " ", regex=True)
              .str.replace(r"\s+", " ", regex=True).str.strip())
FEATURED = {("moving losses off the books", 5), ("moving losses off the books", 9), ("shred or delete documents", 7),
            ("shred or delete documents", 3), ("worried about the stock price and the company's future", 1),
            ("worried about the stock price and the company's future", 3),
            ("special purpose entities and partnerships to hide debt (POIs only)", 1),
            ("special purpose entities and partnerships to hide debt (POIs only)", 4)}
MARKS = {"moving losses off the books": ["Raptor", "$710 million", "losses", "Losses"],
         "shred or delete documents": ["Document Preservation", "retain", "delete", "destroy"],
         "worried about the stock price and the company's future": ["Stock Price", "stock price", "stock"],
         "special purpose entities and partnerships to hide debt (POIs only)": ["Debt Funding", "debt", "partnership"],
         "California energy crisis and electricity prices": ["California", "energy", "electricity", "power"]}
order = ["moving losses off the books", "shred or delete documents", "worried about the stock price and the company's future",
         "special purpose entities and partnerships to hide debt (POIs only)", "California energy crisis and electricity prices"]
Q = []
for q in order:
    d = res[res["query"] == q].sort_values("rank")
    items = []
    for r in d.itertuples():
        items.append(dict(rank=int(r.rank), s=round(float(r.score), 3), date=pd.Timestamp(r.date).strftime("%b %d, %Y"),
                          snd=r.sender, role=r.sender_role, poi=r.sender_poi if isinstance(r.sender_poi, str) else "",
                          to=r.to_poi if isinstance(r.to_poi, str) else "", subj=r.subject or "(no subject)",
                          snip=r.snippet, th=int(r.thread_size), rep=r.first_reply if isinstance(r.first_reply, str) else "",
                          f=(q, int(r.rank)) in FEATURED))
    Q.append(dict(q=q.replace(" (POIs only)", ""), poi="POIs only" in q, marks=MARKS.get(q, []), items=items))
write("search", f"""
<div class="sx" id="sx">
  <div class="sx-bar"><span class="sx-lbl">Ask</span><div class="sx-q"></div></div>
  <div class="sx-opts"><label><input type="checkbox" class="sx-feat"> only results discussed in the text</label><span class="sx-count"></span></div>
  <div class="sx-list"></div>
</div>
<script>
(() => {{
  const Q = {json.dumps(Q)};
  const root = document.getElementById('sx'), qs = root.querySelector('.sx-q'), list = root.querySelector('.sx-list'),
        feat = root.querySelector('.sx-feat'), cnt = root.querySelector('.sx-count');
  let cur = 0;
  const esc = s => String(s).replace(/[&<>"]/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}})[c]);
  const mark = (s, ws) => {{ let t = esc(s); ws.forEach(w => {{ t = t.split(esc(w)).join('<mark>' + esc(w) + '</mark>'); }}); return t; }};
  const draw = () => {{
    const q = Q[cur], items = q.items.filter(i => !feat.checked || i.f);
    qs.querySelectorAll('button').forEach((b, j) => b.classList.toggle('on', j === cur));
    cnt.textContent = items.length + ' of ' + q.items.length + ' results' + (q.poi ? ' · POI senders only' : '');
    list.innerHTML = items.map(i => `<div class="sr${{i.f ? ' f' : ''}}">
      <div class="sr-top"><span class="sr-rank">#${{i.rank}}</span>
        <span class="sr-sim"><i style="width:${{Math.max(0, (i.s - .3) / .4 * 100)}}%"></i></span><span class="sr-s">similarity ${{i.s.toFixed(2)}}</span>
        ${{i.f ? '<span class="sr-feat">discussed below</span>' : ''}}<span class="sr-date">${{i.date}}</span></div>
      <div class="sr-subj">${{mark(i.subj, q.marks)}}</div>
      <div class="sr-snip">${{mark(i.snip, q.marks)}}</div>
      <div class="sr-meta"><span>${{esc(i.snd)}}</span><span class="chip">${{esc(i.role)}}</span>
        ${{i.to ? `<span class="chip poi">to POI: ${{esc(i.to)}}</span>` : ''}}
        <span>thread of ${{i.th}}</span>${{i.rep && i.rep !== 'not tracked' ? `<span>first reply: ${{esc(i.rep)}}</span>` : ''}}</div>
    </div>`).join('') || '<div class="sr-none">No results discussed in the text for this question.</div>';
  }};
  Q.forEach((q, i) => {{ const b = document.createElement('button'); b.textContent = '“' + q.q + '”' + (q.poi ? ' · POIs' : ''); b.onclick = () => {{ cur = i; draw(); }}; qs.appendChild(b); }});
  feat.onchange = draw; draw();
}})();
</script>
""")

# ------------------------------------------------------------------ custom hero header (web page only)
import re as _re
_qmd = (ROOT / "report" / "index.qmd").read_text()
_fm = _qmd.split("---")[1]
_abs = _re.search(r"abstract: \|\n((?:  .*\n)+)", _fm).group(1)
_abs = " ".join(l.strip() for l in _abs.splitlines())
_abs = _re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", esc(_abs).replace("&#x27;", "’"))
_date = pd.Timestamp(_re.search(r"date: (\S+)", _fm).group(1)).strftime("%B %-d, %Y")
_first, _rest = _abs.split(". ", 1)

ART = """
<svg class="hx-art" viewBox="0 0 460 360" aria-hidden="true">
  <path id="hx-path" d="M10,330 C120,300 90,190 200,200 C300,210 290,90 380,70 C420,62 440,40 455,20" fill="none" stroke="#1F2A4A" stroke-opacity=".45" stroke-width="2.5" stroke-dasharray="7 8"/>
  <g class="hx-env e1"><rect x="40" y="150" width="150" height="96" rx="10" fill="#fff"/><path d="M40,160 L115,210 L190,160" fill="none" stroke="#A9B6D9" stroke-width="3"/>
     <text x="56" y="232" font-size="12" font-weight="700" fill="#1F2A4A">Oct 16, 2001</text></g>
  <g class="hx-env e2"><rect x="215" y="200" width="170" height="110" rx="10" fill="#3F5492"/><path d="M215,212 L300,268 L385,212" fill="none" stroke="#7383B6" stroke-width="3"/>
     <text x="232" y="298" font-size="12" font-weight="700" fill="#fff">FW: Raptor unwind</text></g>
  <g class="hx-env e3"><rect x="250" y="40" width="120" height="78" rx="10" fill="#fff"/><path d="M250,50 L310,92 L370,50" fill="none" stroke="#A9B6D9" stroke-width="3"/></g>
  <g class="hx-lens"><circle cx="150" cy="96" r="44" fill="#5BC4B4"/><circle cx="146" cy="92" r="20" fill="none" stroke="#fff" stroke-width="6"/>
     <line x1="160" y1="106" x2="176" y2="122" stroke="#fff" stroke-width="7" stroke-linecap="round"/></g>
  <g class="hx-plane"><path d="M0,-12 L34,0 L0,12 L7,0 z" fill="#fff"/><path d="M0,-12 L7,0 L0,12 L-4,3 z" fill="#DCDDEB"/>
     <animateMotion dur="9s" repeatCount="indefinite" rotate="auto"><mpath href="#hx-path"/></animateMotion></g>
</svg>"""

write("header", f"""
<div class="hx column-screen">
  <div class="hx-in">
    <div class="hx-text">
      <div class="hx-kicker">DSAN 6000 · Big Data and Cloud Computing · Final project</div>
      <h1 class="hx-title">When, Who, <span>What</span></h1>
      <div class="hx-sub">Zooming in on Enron’s collapse through half a million of its own emails</div>
      <div class="hx-chips"><a href="#sec-when"><b>01</b> When · the company</a><a href="#sec-who"><b>02</b> Who · the people</a><a href="#sec-what"><b>03</b> What · the words</a></div>
      <div class="hx-meta">
        <div><span>Authors</span>Noelle Martell · Nkemdibe Okweye · Hillary Metcheka</div>
        <div><span>Affiliation</span>Georgetown University, Data Science and Analytics</div>
        <div><span>Published</span>{_date}</div>
        <div><span>Other formats</span><a href="index.pdf">PDF</a></div>
      </div>
      <div class="hx-btns"><a class="b1" href="index.pdf">Read the PDF</a><a class="b2" href="https://github.com/no252-gu/dsan6000-enron-final-project">Code on GitHub</a></div>
    </div>
    {ART}
  </div>
</div>
<div class="abs-card">
  <div class="abs-lbl">Abstract</div>
  <p class="abs-lead">{_first}.</p>
  <p>{_rest}</p>
  <div class="abs-kw">Enron · Apache Spark · AWS · network analysis · semantic search · FAISS</div>
</div>
""")
