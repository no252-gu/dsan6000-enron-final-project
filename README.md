# Enron Email Corpus Analysis: When, Who, What

**DSAN 6000 · Big Data and Cloud Computing**  
**Team:** Noelle Martell, Nkemdibe Okweye, and Hillary Metcheka

**Final report:** [web version](https://no252-gu.github.io/dsan6000-enron-final-project/) · [PDF](docs/index.pdf)

## Project Overview

We use the Enron Email Corpus (517,401 raw emails from 150 mailboxes) to study how a company communicated while it collapsed. A Spark pipeline on AWS turns the raw emails into a set of tables in S3, and three questions zoom in at different levels:

| | Question | Owner | Notebook |
|---|---|---|---|
| **When** (Q1) | How did the communication network and workload change as Enron fell apart? | Hillary Metcheka | `enron_network.ipynb`, `enron_network_monthly.ipynb` |
| **Who** (Q2) | Did Persons of Interest (POIs) communicate differently from other employees? | Noelle Martell | `enron_poi.ipynb` |
| **What** (Q3) | Can we find the emails that mattered by searching for their meaning? | Nkemdibe Okweye | `embed_emails.py`, `semantic_search.ipynb` |

## Repository Contents

| File | What it is |
|---|---|
| `ingest_enron.py` | Streams the CMU tarball into the S3 data lake as raw Parquet files |
| `enron_eda.ipynb` / `enron_eda.html` | Parses, cleans and deduplicates the emails (517,401 → 255,170) and writes the `messages` table; exploratory charts |
| `enron_network.ipynb` | Q1: monthly share of email among the 10 busiest sender–recipient pairs, 2001 (Spark) |
| `enron_network_monthly.ipynb` | Q1: monthly edge list, network metrics, workload and before/after each 2001 event (Spark) |
| `enron_poi.ipynb` | Q2: `replies` and `people` tables, POI comparison and classifier (Spark) |
| `embed_emails.py` | Q3: cleans each email and embeds it with Spark (`embeddings` table) |
| `semantic_search.ipynb` | Q3: FAISS index and plain-language search, with the sender's network role and reply times |
| `figures/` | Charts exported from the Q1 and Q2 notebooks for the presentation |
| `report/` | Final report source (Quarto manuscript): `index.qmd`, data extracts, and the scripts that build its figures |
| `docs/` | Rendered final report (web page and `index.pdf`), served by GitHub Pages |
| `presentation/` | Final presentation deck (`Enron_When_Who_What.pptx`, PDF copy `Enron_When_Who_What.pdf`) |
| `progress_report/` | Spark progress report (`spark_report.qmd`, rendered PDF) and its chart |
| `requirements.txt` | Python packages for everything above |

## Data Pipeline

Raw data lives in the **data lake** bucket `dsan6000-enron-lake-n2h`; every table we build lives in the **data mart** bucket `dsan6000-enron-mart-n2h`.

| S3 path | Built by | Contents |
|---|---|---|
| `lake/enron/raw/` | `ingest_enron.py` | 517,401 untouched email files |
| `lake/enron/enron_meta.parquet` | team | POI list with each person's email addresses |
| `mart/enron/messages/` | `enron_eda.ipynb` | 255,170 unique, parsed emails |
| `mart/enron/embeddings/` | `embed_emails.py` | 226,504 emails with a 384-number embedding each |
| `mart/enron/faiss/` | `semantic_search.ipynb` | FAISS search index and the matching email table |
| `mart/enron/replies/` | `enron_poi.ipynb` | 199,698 email–recipient pairs: was it answered, and how fast |
| `mart/enron/people/` | `enron_poi.ipynb` | 1,103 people with network, response, send-time and language features |
| `mart/enron/edges/` | `enron_network_monthly.ipynb` | 399,942 monthly sender–recipient edges, weighted by volume and reply speed |

**Run order:** `ingest_enron.py` → `enron_eda.ipynb` → `embed_emails.py` → `enron_poi.ipynb` → `enron_network_monthly.ipynb` → `semantic_search.ipynb`. Everything runs on an EC2 instance with the `LabInstanceProfile` role (for S3 access), Java 17+, and `pip install -r requirements.txt`. The Spark jobs run in local mode on a t3.large; add 8 GB of swap first.

**Rebuilding the report:** `python report/scripts/extract_data.py` pulls the result tables from the executed notebooks, `python report/scripts/make_figures.py` and `python report/scripts/make_widgets.py` draw the figures, and `quarto render report` writes the web page and PDF to `docs/`.

## Q1: How did communication and workload change as Enron fell apart?

**Notebooks:** `enron_network.ipynb` (Hillary Metcheka) covers the monthly concentration of the 10 busiest sender–recipient pairs in 2001. `enron_network_monthly.ipynb` covers the monthly network, workload and event analysis below.

**What it does.** Spark builds a **monthly edge list**, `enron/edges/`: 399,942 rows, one per month, sender and recipient, partitioned by month. Each edge is weighted by email volume and reply speed (`emails × (1 + exp(-median reply hours / 24))`), with reply speed taken from the Q2 `replies` table. For each month from 1999 to 2002 with 500+ internal emails, the notebook computes:
- PageRank, sampled betweenness, Louvain communities and modularity, and reciprocity
- the top 1% of people's share of PageRank
- how central the POIs were that month

It also tracks workload by month (emails per active sender, after-hours and weekend share, reply rate, median reply time). Finally, it compares the 30 days before and after Skilling's resignation, the restatement and the bankruptcy, using chi-square and Mann-Whitney tests.

**Findings.**
- **After the restatement (Oct 16, 2001), people answered more and faster.** The reply rate went from 10% to 17%, and the median reply time from 1.3 to 0.7 hours (both p < 0.001).
- **In the crisis, email became more two-way and more centered on a few people.** Reciprocity rose from about 0.11 to 0.20 in October 2001. The top 1% of people's share of PageRank rose from about 0.11 to 0.19, with Lay, Whalley and Lavorato among the most central. Meanwhile the 10 busiest pairs' share of email fell (`enron_network.ipynb`): activity spread across more pairs while importance concentrated in a few people.
- **After the bankruptcy (Dec 2), the weekend share of email doubled** (2.8% to 5.9%, p < 0.001), the after-hours share rose (12.4% to 13.9%, p = 0.007), and the reply rate fell (15% to 12%).
- **Skilling's resignation (Aug 14) changed little.** Only small shifts in after-hours share and reply time, both with p ≈ 0.04.
- **POIs ranked around the 80th percentile of PageRank in most months**, until they disappear from the corpus after early 2002.

**How to run.** Same setup as `enron_poi.ipynb`, which must run first because the edges reuse its `replies` table. A full run takes about 3 minutes.

## Q2: Do Persons of Interest communicate differently?

**Notebook:** `enron_poi.ipynb` (Noelle Martell)

**What it does.** Spark reads the 253,306 clean emails from 1998–2002 and builds:
- **`enron/replies/`**: one row per email and recipient (emails to 5 or fewer people), recording whether the recipient replied in the same thread within 7 days and how fast. There are 199,698 rows, partitioned by month. Q1 can reuse this table for workload signals.
- **`enron/people/`**: one row per person who sent 20+ internal emails, with automated accounts removed. There are 1,103 people, 11 of them POIs. Each row has:
  - network position: contacts, PageRank, betweenness
  - response behavior: reply rate, reply speed, share of own emails ignored
  - send times: after hours and weekends, on a Houston clock, from exact timestamps only (see the timestamp note below)
  - language: VADER sentiment, hedging and secrecy terms per 1,000 words

The notebook then compares POIs with other mailbox owners and other employees using Mann-Whitney tests with Benjamini-Hochberg correction. It also tests whether logistic regression and random forest models can flag POIs, using repeated stratified cross-validation and precision/recall metrics.

**Findings.**
- POIs were network hubs. They heard from a median of 195 people, against 131 for other mailbox owners and 56 for other employees.
- Their own emails went unanswered more often (95% vs. 92% vs. 88%), they answered less (4% vs. 10% vs. 8%), and they sent more weekday email after hours (22% vs. 8% vs. 8%).
- Their language was no different: no significant gap in sentiment, hedging, or secrecy terms.
- The best classifier reaches an average precision of 0.15, against a 0.01 random baseline. It places 2 of the 11 POIs in its top 11, and its other top picks are mostly senior executives.
- These patterns describe role and behavior, not intent or guilt.

**How to run.** Run it on an EC2 instance with `LabInstanceProfile` attached and 8 GB of swap. Install with `pip install -r requirements.txt`, then execute with `jupyter nbconvert --to notebook --execute --inplace enron_poi.ipynb`. A full run takes about 8 minutes on a t3.large in Spark local mode. Settings are at the top of the notebook: `TEST_LIMIT` runs a quick test, and `UPLOAD_TO_S3` controls uploading.

**Known limits.**
- Only 11 of the 28 POIs sent enough email to compare.
- A reply is only visible if one side's mailbox is in the corpus.
- Personal alias addresses (e.g. `lavorato@` vs. `john.lavorato@`) are not merged, except for POIs.

## Q3: Can we find the emails that mattered by their meaning?

**Notebooks:** `embed_emails.py` and `semantic_search.ipynb` (Nkemdibe Okweye)

**What it does.** Spark cuts quoted replies and forwards out of each email, drops near-empty ones, and embeds the remaining 226,504 emails in parallel with `all-MiniLM-L6-v2` (`enron/embeddings/`). The notebook loads the vectors into a FAISS index (exact cosine similarity) and saves it to S3. A plain-English question is embedded with the same model and matched against every email in well under a second. Each result shows:
- the sender, date, subject and a preview
- whether the sender is a POI, and their **network role** from the Q2 `people` table (POI, mailbox owner or employee; hub, well connected or typical by PageRank)
- the **reply time**: how long the first recipient took to answer, from the Q2 `replies` table

`show_thread()` opens the full thread of any result, with who replied and how fast. Searches can be limited to emails involving POIs.

**Findings.** Plain questions surface the key documents without keyword matching: the Raptor unwind emails, Enron's document-preservation notices from October 2001, an employee writing to Ken Lay about the stock price, and POI emails about debt funding.

**How to run.** Run `python embed_emails.py --limit 2000` as a quick test, then `python embed_emails.py` for the full run (about 45–90 minutes on a t3.large). Then run `semantic_search.ipynb`. It reads the Q2 tables from `~/enron_out` if present, otherwise from S3.

## Timestamp note (affects send-time measures)

Emails from before Enron's 2001 move to Outlook were stored with seconds always `:00` and a clock shifted by several hours. They peak at 4–5 am Houston time, against 10–11 am for emails with exact timestamps. These pre-Outlook emails are 100% of the 2000 data and fade out between April and August 2001. Counting them makes after-hours email look like it fell from about 55% to 15% during 2001, when it was steady at about 13–16%. So all after-hours and weekend measures (Q1 and Q2) use only exact-timestamp emails, and the monthly trends for them start in April 2001. Reply times are less affected, because both emails in a pair usually come from the same system. The EDA notebook's send-time heatmap predates this fix.

## Limitations and Next Steps

- **Behavior, not intent.** All three questions describe how people communicated, not why, and nothing here measures guilt.
- **Coverage.** The corpus is 150 mailboxes chosen by investigators, not the whole company, and a reply is only visible when one side's mailbox is in the corpus.
- **Next steps:** an interactive visualization of the network and workload over time, a standalone search app, merging personal alias addresses for everyone (not just POIs), and redoing the EDA send-time heatmap with exact timestamps.
