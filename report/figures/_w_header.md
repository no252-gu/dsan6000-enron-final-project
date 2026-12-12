```{=html}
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
        <div><span>Published</span>December 13, 2026</div>
        <div><span>Other formats</span><a href="index.pdf">PDF</a></div>
      </div>
      <div class="hx-btns"><a class="b1" href="index.pdf">Read the PDF</a><a class="b2" href="https://github.com/no252-gu/dsan6000-enron-final-project">Code on GitHub</a></div>
    </div>
    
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
</svg>
  </div>
</div>
<div class="abs-card">
  <div class="abs-lbl">Abstract</div>
  <p class="abs-lead">In 2001, Enron went from one of America’s largest companies to bankruptcy in under four months, and left behind one of the few large, real corporate email archives available for research.</p>
  <p>We use the Enron Email Corpus (517,401 raw files from 150 mailboxes) to ask three questions, each zooming in further. <b>When</b> did the company’s communication change? <b>Who</b> sat at the center, and did the 28 persons of interest (POIs) write differently? <b>What</b> were people saying, and can the emails that mattered be found by meaning rather than keywords? A pipeline on AWS streams the raw corpus into an S3 data lake and deduplicates it into 255,170 unique emails. Apache Spark then builds a monthly network, a table of 199,698 email–recipient pairs with reply times, per-person profiles, and 384-dimensional embeddings for 226,504 emails, searched with a FAISS index. We find that after Enron disclosed a $618 million loss on October 16, 2001, the share of emails answered rose from 10% to 17% and the median reply time halved, while email spread across far more pairs. After the bankruptcy, weekend email doubled. The POIs were hubs, hearing from a median of 195 people, but their language was indistinguishable from everyone else’s, and a classifier built on email behavior flagged only 2 of 11. Semantic search, by contrast, surfaced the Raptor unwind entries and the document-preservation notices from plain-English questions. Patterns show where to look; reading the emails shows what happened.</p>
  <div class="abs-kw">Enron · Apache Spark · AWS · network analysis · semantic search · FAISS</div>
</div>
```
