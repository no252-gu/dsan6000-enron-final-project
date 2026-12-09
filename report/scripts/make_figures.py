"""Build every report figure twice: an interactive Plotly fragment for the web page
and a static PNG for the PDF. Both come from the same figure object, so they match.

Run from the repo root after extract_data.py:
    python report/scripts/make_figures.py
Needs: pandas, plotly, kaleido (and Chrome, which kaleido uses for the PNGs).
"""
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "report" / "data"
FIGS = ROOT / "report" / "figures"
FIGS.mkdir(parents=True, exist_ok=True)

# ---- Editorial palette: one accent, red reserved for the 2001 events, grays for context
INK, MUTED, GRID = "#1F2A4A", "#5A6380", "#E6E8F0"
ACCENT = "#3F5492"       # the data we are talking about (deck blue)
EVENT = "#1E8A7A"        # the crisis events (deep teal)
TEAL = "#5BC4B4"         # highlights, as in the deck
GRAY = "#7383B6"         # comparison group 1
LIGHT = "#B8C0DD"        # comparison group 2 / "before"
FONT = "Inter, 'Helvetica Neue', Arial, sans-serif"

EVENTS = [("2001-08-14", "Skilling resigns", 0),
          ("2001-10-16", "$618M loss disclosed", 1),
          ("2001-12-02", "Bankruptcy", 0)]


def style(fig, height, title=None, legend=False):
    fig.update_layout(
        height=height, template="none", font=dict(family=FONT, size=13, color=INK),
        margin=dict(l=60, r=30, t=70 if title else 30, b=50),
        paper_bgcolor="white", plot_bgcolor="white", showlegend=legend,
        hoverlabel=dict(bgcolor="white", bordercolor="#d0d0d0", font=dict(family=FONT, size=12, color=INK)),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, font=dict(size=12)),
    )
    if title:
        fig.update_layout(title=dict(text=title, x=0, xanchor="left", font=dict(size=16, color=INK)))
    fig.update_xaxes(showgrid=False, linecolor="#c8c8c8", ticks="outside", tickcolor="#c8c8c8",
                     tickfont=dict(color=MUTED, size=12), title_font=dict(color=MUTED, size=12))
    fig.update_yaxes(gridcolor=GRID, zeroline=False, linecolor="rgba(0,0,0,0)",
                     tickfont=dict(color=MUTED, size=12), title_font=dict(color=MUTED, size=12))
    fig.update_annotations(font=dict(family=FONT))
    return fig


def event_lines(fig, rows=1, cols=1, label_row=1):
    for r in range(1, rows + 1):
        for c in range(1, cols + 1):
            for d, name, _ in EVENTS:
                fig.add_vline(x=pd.Timestamp(d).timestamp() * 1000, line=dict(color=EVENT, width=1.2, dash="dot"),
                              row=r, col=c)
    for d, name, level in EVENTS:
        fig.add_annotation(x=d, y=1.0, yref="y domain" if label_row == 1 else f"y{label_row} domain",
                           text=name, showarrow=False, yanchor="bottom", xanchor="left", xshift=3,
                           yshift=4 + 16 * level, font=dict(color=EVENT, size=11))


def save(fig, name, png_width=1000, svg=False):
    if svg:  # diagrams: a scaled image reads better than a reflowing plot
        fig.write_image(FIGS / f"{name}.svg", width=png_width, height=fig.layout.height)
        fig.write_image(FIGS / f"{name}.png", width=png_width, height=fig.layout.height, scale=2)
        print("wrote", name)
        return
    html = fig.to_html(full_html=False, include_plotlyjs=False, div_id=f"plot-{name}",
                       config={"displayModeBar": False, "responsive": True})
    (FIGS / f"_{name}.md").write_text("```{=html}\n<div class=\"plotly-figure\">\n" + html + "\n</div>\n```\n")
    fig.write_image(FIGS / f"{name}.png", width=png_width, height=fig.layout.height, scale=2)
    print("wrote", name)


# ---------------------------------------------------------------- Q1: volume with the events
work = pd.read_csv(DATA / "workload_monthly.csv", parse_dates=["month_start"])
net = pd.read_csv(DATA / "network_monthly.csv", parse_dates=["month_start"])
win = lambda d: d[(d.month_start >= "2001-02-01") & (d.month_start <= "2002-03-01")]
work, net = win(work), win(net)

fig = go.Figure(go.Bar(
    x=work.month_start + pd.Timedelta(days=14), y=work.emails_sent,
    marker_color=[TEAL if v == work.emails_sent.max() else ACCENT for v in work.emails_sent], marker_cornerradius=4,
    marker_line_width=0, width=1000 * 3600 * 24 * 24,
    customdata=work[["month", "active_senders"]],
    hovertemplate="<b>%{customdata[0]}</b><br>%{y:,} emails sent<br>%{customdata[1]:,} active senders<extra></extra>"))
peak = work.loc[work.emails_sent.idxmax()]
fig.add_annotation(x=peak.month_start + pd.Timedelta(days=14), y=peak.emails_sent, text=f"<b>{peak.emails_sent:,.0f}</b>",
                   showarrow=False, yanchor="top", yshift=-6, font=dict(color="white", size=12))
event_lines(fig)
style(fig, 440)
fig.update_layout(margin=dict(t=60))
fig.update_yaxes(title=dict(text="Emails sent by staff per month", font=dict(size=12, color=MUTED)), tickformat=",")
fig.update_xaxes(dtick="M2", tickformat="%b<br>%Y")
save(fig, "q1_volume")

# ---------------------------------------------------------------- Q1: network small multiples
panels = [("people", "Active people", ",.0f"),
          ("reciprocity", "Two-way ties (reciprocity)", ".0%"),
          ("top1pct_pagerank_share", "Top 1% share of PageRank", ".0%")]
fig = make_subplots(rows=3, cols=1, shared_xaxes=True, vertical_spacing=0.09,
                    subplot_titles=[p[1] for p in panels])
for i, (col, label, fmt) in enumerate(panels, start=1):
    fig.add_trace(go.Scatter(
        x=net.month_start, y=net[col], mode="lines+markers", line=dict(color=ACCENT, width=3, shape="spline", smoothing=0.6),
        fill="tozeroy" if i == 1 else None, fillcolor="rgba(63,84,146,0.08)",
        marker=dict(size=8, color=[TEAL if m.month == 10 and m.year == 2001 else ACCENT for m in net.month_start], line=dict(color="white", width=1.5)),
        hovertemplate=f"<b>%{{x|%b %Y}}</b><br>{label}: %{{y:{fmt}}}<extra></extra>"), row=i, col=1)
    fig.update_yaxes(tickformat=fmt, row=i, col=1)
event_lines(fig, rows=3)
style(fig, 640)
fig.update_layout(margin=dict(t=70))
fig.update_annotations(selector=dict(text="Active people"), font=dict(size=13, color=INK))
for a in fig.layout.annotations:
    if a.text in [p[1] for p in panels]:
        a.update(x=0, xanchor="left", font=dict(size=13, color=INK))
fig.update_xaxes(dtick="M2", tickformat="%b<br>%Y", row=3, col=1)
save(fig, "q1_network")

# ---------------------------------------------------------------- Q1: workload 2x2
quad = [("reply_rate", "Reply rate (direct emails answered within 7 days)", ".0%"),
        ("median_reply_hours", "Median hours to reply", ".1f"),
        ("after_hours_share", "After-hours share, weekdays (exact timestamps)", ".0%"),
        ("weekend_share", "Weekend share (exact timestamps)", ".1%")]
fig = make_subplots(rows=2, cols=2, shared_xaxes=True, vertical_spacing=0.16, horizontal_spacing=0.09,
                    subplot_titles=[q[1] for q in quad])
for k, (col, label, fmt) in enumerate(quad):
    r, c = k // 2 + 1, k % 2 + 1
    d = work.dropna(subset=[col])
    fig.add_trace(go.Scatter(
        x=d.month_start, y=d[col], mode="lines+markers", line=dict(color=ACCENT, width=3, shape="spline", smoothing=0.6),
        fill="tozeroy", fillcolor="rgba(63,84,146,0.08)",
        marker=dict(size=8, color=[TEAL if m.month == 10 and m.year == 2001 else ACCENT for m in d.month_start], line=dict(color="white", width=1.5)),
        hovertemplate=f"<b>%{{x|%b %Y}}</b><br>%{{y:{fmt}}}<extra></extra>"), row=r, col=c)
    fig.update_yaxes(tickformat=fmt, rangemode="tozero", row=r, col=c)
for r in (1, 2):
    for c in (1, 2):
        for dte, _, _ in EVENTS:
            fig.add_vline(x=pd.Timestamp(dte).timestamp() * 1000, line=dict(color=EVENT, width=1.2, dash="dot"), row=r, col=c)
style(fig, 560)
for a in fig.layout.annotations:
    a.update(x=a.x - 0.22 if a.x < 0.5 else a.x - 0.22, xanchor="left", font=dict(size=12.5, color=INK))
fig.update_xaxes(dtick="M3", tickformat="%b<br>%Y")
save(fig, "q1_workload")

# ---------------------------------------------------------------- Q1: before / after each event
ev = pd.read_csv(DATA / "event_tests.csv")
metrics = [("reply rate (%)", "Reply rate", "%"), ("median reply hours", "Median hours to reply", " h"),
           ("weekend share (%)", "Weekend share", "%"), ("after-hours share (%)", "After-hours share", "%")]
order = ["Skilling resigns", "Earnings restatement", "Bankruptcy filing"]
labels = {"Skilling resigns": "Skilling resigns<br><span style='font-size:11px'>Aug 14</span>",
          "Earnings restatement": "$618M loss disclosed<br><span style='font-size:11px'>Oct 16</span>",
          "Bankruptcy filing": "Bankruptcy<br><span style='font-size:11px'>Dec 2</span>"}
fig = make_subplots(rows=1, cols=4, shared_yaxes=True, horizontal_spacing=0.05,
                    subplot_titles=[m[1] for m in metrics])
for j, (key, title, unit) in enumerate(metrics, start=1):
    d = ev[ev.metric == key].set_index("event").loc[order].reset_index()
    y = [labels[e] for e in d.event]
    for _, row in d.iterrows():
        yy = labels[row.event]
        sig = row.p < 0.05
        fig.add_trace(go.Scatter(x=[row["30 days before"], row["30 days after"]], y=[yy, yy], mode="lines",
                                 line=dict(color=ACCENT if sig else LIGHT, width=3), hoverinfo="skip",
                                 showlegend=False), row=1, col=j)
    fig.add_trace(go.Scatter(x=d["30 days before"], y=y, mode="markers", name="30 days before",
                             marker=dict(size=13, color="white", line=dict(color=GRAY, width=2)),
                             showlegend=(j == 1),
                             customdata=d[["p"]],
                             hovertemplate=f"Before: %{{x:.1f}}{unit}<extra></extra>"), row=1, col=j)
    fig.add_trace(go.Scatter(x=d["30 days after"], y=y, mode="markers", name="30 days after",
                             marker=dict(size=13, color=[ACCENT if p < 0.05 else GRAY for p in d.p],
                                         line=dict(color="white", width=1.5)),
                             showlegend=(j == 1),
                             customdata=d[["p", "30 days before"]],
                             hovertemplate=f"After: %{{x:.1f}}{unit}<br>Before: %{{customdata[1]:.1f}}{unit}"
                                           "<br>p = %{customdata[0]:.3f}<extra></extra>"), row=1, col=j)
    for _, row in d.iterrows():
        if row.p < 0.05:
            txt = "p < 0.001" if row.p < 0.001 else f"p = {row.p:.3f}"
            fig.add_annotation(x=row["30 days after"], y=labels[row.event], text=txt, showarrow=False,
                               yshift=-17, font=dict(size=10, color=ACCENT), row=1, col=j)
    lo = min(d["30 days before"].min(), d["30 days after"].min())
    hi = max(d["30 days before"].max(), d["30 days after"].max())
    pad = (hi - lo) * 0.25 + 0.3
    fig.update_xaxes(range=[max(0, lo - pad), hi + pad], row=1, col=j, showgrid=True, gridcolor=GRID)
style(fig, 330, legend=True)
fig.update_layout(margin=dict(l=150, t=80))
fig.update_yaxes(range=[2.6, -0.5], tickfont=dict(color=INK, size=12))
for a in fig.layout.annotations:
    if a.text in [m[1] for m in metrics]:
        a.update(font=dict(size=13, color=INK))
fig.update_layout(legend=dict(y=1.22))
save(fig, "q1_events")

# ---------------------------------------------------------------- Q2: effect sizes (forest)
poi = pd.read_csv(DATA / "poi_features.csv")
family = {
    "Share of received email from POIs": "Network", "Share of sent email to POIs": "Network",
    "People heard from": "Network", "PageRank": "Network", "People written to": "Network",
    "Betweenness": "Network", "Emails received (internal)": "Volume", "Emails sent": "Volume",
    "Recipients per email": "Volume", "Median words per email": "Volume",
    "After-hours share (weekdays)": "Timing", "Weekend share": "Timing",
    "Share of own emails ignored": "Response", "Reply rate (answers others)": "Response",
    "Median hours to reply": "Response", "Median hours waiting for a reply": "Response",
    "Share of sent email that are replies": "Response",
    "Hedging per 1k words": "Language", "Mean sentiment": "Language",
    "Share of negative emails": "Language", "Secrecy terms per 1k words": "Language",
}
poi["family"] = poi.feature.map(family)
poi["sig"] = poi["p (BH-adjusted)"] < 0.05
poi = poi.sort_values("effect (rank-biserial)")
fig = go.Figure()
for sig, color, name in [(False, LIGHT, "Not significant"), (True, ACCENT, "Significant after BH correction")]:
    d = poi[poi.sig == sig]
    for _, r in d.iterrows():
        fig.add_shape(type="line", x0=0, x1=r["effect (rank-biserial)"], y0=r.feature, y1=r.feature,
                      line=dict(color=color, width=2))
    fig.add_trace(go.Scatter(
        x=d["effect (rank-biserial)"], y=d.feature, mode="markers", name=name,
        marker=dict(size=[13 if f == "Language" else 11 for f in d.family],
                    symbol=["diamond" if f == "Language" else "circle" for f in d.family],
                    color=color, line=dict(color="white", width=1.5)),
        customdata=d[["family", "POI median", "Other owners median", "Other employees median", "p (BH-adjusted)"]],
        hovertemplate="<b>%{y}</b> (%{customdata[0]})<br>Effect: %{x:+.2f}<br>"
                      "Median: POIs %{customdata[1]:,.3~f} · owners %{customdata[2]:,.3~f} · staff %{customdata[3]:,.3~f}"
                      "<br>BH-adjusted p = %{customdata[4]:.3f}<extra></extra>"))
fig.add_vline(x=0, line=dict(color="#9a9a9a", width=1))
lang = poi[poi.family == "Language"].feature.tolist()
fig.add_annotation(x=-0.95, y="Median hours to reply", text="◆ <b>Language features</b><br>(sentiment, hedging, secrecy,<br>negativity): none significant",
                   showarrow=False, xanchor="left", align="left", font=dict(size=11.5, color=MUTED))
fig.add_annotation(x=0.98, y=0.02, xref="x", yref="paper", text="POIs score higher →", showarrow=False,
                   xanchor="right", font=dict(size=11, color=MUTED))
fig.add_annotation(x=-0.98, y=0.02, xref="x", yref="paper", text="← POIs score lower", showarrow=False,
                   xanchor="left", font=dict(size=11, color=MUTED))
style(fig, 640, legend=True)
fig.update_xaxes(range=[-1, 1], title="Effect size (rank-biserial correlation, POIs vs. everyone else)",
                 showgrid=True, gridcolor=GRID, zeroline=False)
fig.update_yaxes(tickfont=dict(color=INK, size=12), showgrid=False)
fig.update_layout(margin=dict(l=250))
save(fig, "q2_effects")

# ---------------------------------------------------------------- Q2: group medians, dot plot
show = [("People heard from", "{:,.0f}"), ("People written to", "{:,.0f}"),
        ("Share of own emails ignored", "{:.0%}"), ("Reply rate (answers others)", "{:.0%}"),
        ("After-hours share (weekdays)", "{:.0%}"), ("Mean sentiment", "{:.2f}"),
        ("Hedging per 1k words", "{:.1f}")]
groups = [("POI median", "POIs", ACCENT, 15), ("Other owners median", "Other mailbox owners", GRAY, 12),
          ("Other employees median", "Other employees", LIGHT, 12)]
fig = make_subplots(rows=len(show), cols=1, vertical_spacing=0.03)
p_idx = poi.set_index("feature")
for i, (feat, fmt) in enumerate(show, start=1):
    row = p_idx.loc[feat]
    vals = [row[g[0]] for g in groups]
    hi = max(vals) * 1.12
    sfx = "" if i == 1 else str(i)
    fig.add_shape(type="line", x0=0, x1=hi, y0=0, y1=0, line=dict(color=GRID, width=2), row=i, col=1)
    fig.add_shape(type="line", x0=min(vals), x1=max(vals), y0=0, y1=0, line=dict(color="#dfe3e8", width=7), row=i, col=1)
    for col, name, color, size in groups:
        fig.add_trace(go.Scatter(
            x=[row[col]], y=[0], mode="markers", name=name, showlegend=(i == 1),
            marker=dict(size=size, color=color, line=dict(color="white", width=1.5)),
            hovertemplate=f"<b>{feat}</b><br>{name}: {fmt.format(row[col])}<extra></extra>"), row=i, col=1)
    fig.add_annotation(x=0, xref="paper", y=0, yref=f"y{sfx}", text=f"<b>{feat}</b>",
                       showarrow=False, xanchor="right", xshift=-12, font=dict(size=12, color=INK))
    fig.add_annotation(x=row["POI median"], xref=f"x{sfx}", y=0, yref=f"y{sfx}", text=fmt.format(row["POI median"]),
                       showarrow=False, yshift=16, font=dict(size=11.5, color=ACCENT))
    o, e = row["Other owners median"], row["Other employees median"]
    if abs(o - e) < hi * 0.08:
        fig.add_annotation(x=(o + e) / 2, xref=f"x{sfx}", y=0, yref=f"y{sfx}", text=f"{fmt.format(o)} · {fmt.format(e)}",
                           showarrow=False, yshift=-16, font=dict(size=11, color=MUTED))
    else:
        for v in (o, e):
            fig.add_annotation(x=v, xref=f"x{sfx}", y=0, yref=f"y{sfx}", text=fmt.format(v),
                               showarrow=False, yshift=-16, font=dict(size=11, color=MUTED))
    fig.update_xaxes(range=[0, hi], visible=False, row=i, col=1)
    fig.update_yaxes(visible=False, range=[-1, 1], row=i, col=1)
style(fig, 600, legend=True)
fig.update_layout(margin=dict(l=230, t=50, r=30), legend=dict(y=1.05))
fig.add_annotation(x=0, xref="paper", y=-0.04, yref="paper", text="Each row starts at zero. Group medians; people with 20+ internal emails sent.",
                   showarrow=False, xanchor="left", font=dict(size=11, color=MUTED))
save(fig, "q2_medians")

# ---------------------------------------------------------------- Q2: who the model ranks highest
rank = pd.read_csv(DATA / "poi_ranking.csv").head(15).iloc[::-1]
def label(r):
    if r.is_poi:
        return f"<b>{r.person}</b> (POI, {r.verdict})"
    return "Employee, mailbox owner" if r.is_owner else "Employee"
rank["label"] = [f"#{15 - k}  " + label(r) for k, (_, r) in enumerate(rank.iterrows())]
fig = go.Figure(go.Bar(
    x=rank.score, y=rank.label, orientation="h",
    marker=dict(color=[TEAL if p else LIGHT for p in rank.is_poi], line_width=0, cornerradius=4),
    customdata=rank[["emails_sent"]],
    hovertemplate="%{y}<br>Model score: %{x:.3f}<br>Emails sent: %{customdata[0]:,}<extra></extra>"))
fig.add_vline(x=0, line=dict(color="#9a9a9a", width=1))
style(fig, 470)
fig.update_xaxes(range=[0.75, 1.0], title="Model score (higher = more POI-like email behavior)",
                 showgrid=True, gridcolor=GRID)
fig.update_yaxes(tickfont=dict(size=12, color=INK), showgrid=False)
fig.update_layout(margin=dict(l=300))
save(fig, "q2_ranking")

# ---------------------------------------------------------------- Diagrams (shapes, exported the same way)
def box(fig, x0, y0, x1, y1, text, fill, color="white", size=13):
    fig.add_shape(type="rect", x0=x0, y0=y0, x1=x1, y1=y1, fillcolor=fill, line=dict(width=0), layer="below")
    fig.add_annotation(x=(x0 + x1) / 2, y=(y0 + y1) / 2, text=text, showarrow=False,
                       font=dict(color=color, size=size, family=FONT), align="center")


def arrow(fig, x0, y0, x1, y1):
    fig.add_annotation(x=x1, y=y1, ax=x0, ay=y0, xref="x", yref="y", axref="x", ayref="y", text="",
                       showarrow=True, arrowhead=2, arrowsize=1.1, arrowwidth=1.6, arrowcolor="#8a8f98")


def canvas(height, xr=(0, 100), yr=(0, 50)):
    fig = go.Figure()
    fig.update_layout(height=height, template="none", paper_bgcolor="white", plot_bgcolor="white",
                      margin=dict(l=10, r=10, t=10, b=10), font=dict(family=FONT), showlegend=False)
    fig.update_xaxes(visible=False, range=list(xr), fixedrange=True)
    fig.update_yaxes(visible=False, range=list(yr), fixedrange=True)
    return fig


PALE = "#DCDDEB"
fig = canvas(430, yr=(0, 60))
box(fig, 1, 24, 19, 36, "<b>CMU Enron corpus</b><br>517,401 raw files<br>150 mailboxes", "#F0F2F8", INK, 12)
box(fig, 24, 24, 42, 36, "<b>S3 data lake</b><br>raw Parquet<br><span style='font-size:11px'>ingest_enron.py</span>", PALE, INK, 12)
box(fig, 47, 24, 65, 36, "<b>Parse + dedupe</b><br>255,170 unique emails<br><span style='font-size:11px'>S3 data mart · messages</span>", ACCENT, "white", 12)
for x0, x1 in [(19, 24), (42, 47)]:
    arrow(fig, x0, 30, x1, 30)
rows = [(50, "<b>Spark: network</b> · edges, workload", "<b>Q1 · When</b>"),
        (30, "<b>Spark: people</b> · replies, features", "<b>Q2 · Who</b>"),
        (10, "<b>Spark: embed</b> → FAISS index", "<b>Q3 · What</b>")]
for y, job, q in rows:
    box(fig, 70, y - 5, 88, y + 5, job, PALE, INK, 11.5)
    box(fig, 90, y - 5, 99, y + 5, q, INK, "white", 12)
    arrow(fig, 65, 30, 70, y)
    arrow(fig, 88, y, 90, y)
fig.add_annotation(x=79, y=58, text="all tables live in S3 (lake → mart)", showarrow=False,
                   font=dict(size=11, color=MUTED))
save(fig, "diagram_pipeline", png_width=1100, svg=True)

fig = canvas(170, yr=(0, 20))
steps = [("1 · Clean", "Spark strips quoted replies,<br>forwards and empty emails"),
         ("2 · Embed", "all-MiniLM-L6-v2 → 384 numbers<br>per email, 64 partitions"),
         ("3 · Index", "FAISS exact cosine index<br>226,504 vectors, saved to S3"),
         ("4 · Search", "a plain-English question is<br>embedded and matched in &lt;1 s"),
         ("5 · Review", "a person reads each hit<br>with its thread and replies")]
for k, (h, t) in enumerate(steps):
    x0 = 1 + k * 20
    box(fig, x0, 11, x0 + 17, 19, f"<b>{h}</b>", ACCENT if k in (1, 3) else PALE, "white" if k in (1, 3) else INK, 13)
    fig.add_annotation(x=x0 + 8.5, y=5.5, text=t, showarrow=False, font=dict(size=11, color=MUTED), align="center")
    if k < 4:
        arrow(fig, x0 + 17, 15, x0 + 20, 15)
save(fig, "diagram_search", png_width=1100, svg=True)

# ---------------------------------------------------------------- Q3: search results as email cards (HTML) + table (PDF)
import html as _html

res = pd.read_csv(DATA / "search_results.csv")
for c in ("subject", "snippet"):
    res[c] = res[c].str.replace(r"(\\r\\n|\\t|[\r\n\t])+", " ", regex=True).str.replace(r"\s+", " ", regex=True).str.strip()
PICKS = [  # (query, ranks to show, highlight words)
    ("moving losses off the books", [5, 9], ["Raptor", "$710"]),
    ("shred or delete documents", [7, 3], ["Document Preservation", "retain"]),
    ("worried about the stock price and the company's future", [1, 3], ["stock price"]),
    ("special purpose entities and partnerships to hide debt (POIs only)", [1, 4], ["Debt Funding", "bankruptcy"]),
]


def mark(text, words):
    t = _html.escape(str(text))
    for w in words:
        t = t.replace(_html.escape(w), f"<mark>{_html.escape(w)}</mark>")
    return t


cards, rows = [], []
for q, ranks, words in PICKS:
    shown = q.replace(" (POIs only)", "")
    cards.append(f'<p class="query">{_html.escape(shown)}{" <small>(POIs only)</small>" if "POIs only" in q else ""}</p>')
    for rk in ranks:
        r = res[(res["query"] == q) & (res["rank"] == rk)].iloc[0]
        to_poi = r.get("to_poi")
        flag = f'<span class="flag">to POI: {_html.escape(str(to_poi))}</span>' if isinstance(to_poi, str) else ""
        reply = r.first_reply if isinstance(r.first_reply, str) else ""
        reply_txt = f"<span>first reply: {_html.escape(reply)}</span>" if reply and reply != "not tracked" else ""
        cards.append(
            '<div class="email-card"><div class="meta">'
            f'<span class="rank">#{rk} · similarity {r.score:.2f}</span>'
            f'<span class="when">{pd.Timestamp(r.date):%b %d, %Y}</span>'
            f'<span>{_html.escape(r.sender)}</span>{flag}{reply_txt}</div>'
            f'<div class="subject">{mark(r.subject if isinstance(r.subject, str) else "(no subject)", words)}</div>'
            f'<div class="snippet">{mark(r.snippet, words)}</div></div>')
        rows.append(f"| {shown} | {rk} | {pd.Timestamp(r.date):%Y-%m-%d} | "
                    f"{(r.subject if isinstance(r.subject, str) else '(no subject)').replace('|', '/')} |")
(FIGS / "_q3_cards.md").write_text("```{=html}\n" + "\n".join(cards) + "\n```\n")
def tex(x):
    for a, b in [("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"), ("$", r"\$"), ("#", r"\#"),
                 ("_", r"\_"), ("{", r"\{"), ("}", r"\}"), ("~", r"\textasciitilde{}"), ("^", r"\^{}")]:
        x = x.replace(a, b)
    return x


lines = [r"\begin{table}[H]\centering\small", r"\begin{tabular}{p{4.6cm}cp{1.8cm}p{6.6cm}}", r"\hline",
         r"\textbf{Query} & \textbf{Rank} & \textbf{Date} & \textbf{Subject of the retrieved email} \\ \hline"]
for q, ranks, _ in PICKS:
    for rk in ranks:
        r = res[(res["query"] == q) & (res["rank"] == rk)].iloc[0]
        subj = r.subject if isinstance(r.subject, str) else "(no subject)"
        lines.append(f"{tex(q.replace(' (POIs only)', ' (POIs only)'))} & {rk} & {pd.Timestamp(r.date):%Y-%m-%d} & {tex(subj)} \\\\")
lines += [r"\hline", r"\end{tabular}",
          r"\caption{Selected results for four plain-English queries (rank among the top 10).}", r"\end{table}"]
(FIGS / "_q3_table.md").write_text("```{=latex}\n" + "\n".join(lines) + "\n```\n")
print("wrote q3_cards / q3_table")
