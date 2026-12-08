# Enron Email Corpus Analysis

**DSAN 6000 · Big Data and Cloud Computing**  
**Team:** Noelle Martell, Nkemdibe Okweye, and Hillary Metcheka

## Project Overview

We use the Enron Email Corpus to explore how employees communicated during the company’s collapse. Our project combines an analysis of the email network, a comparison of communication patterns among people identified as Persons of Interest (POIs), and a semantic search tool for exploring the emails.

## Repository Contents

- `ingest_enron.py` — Data ingestion script
- `enron_eda.ipynb` — Exploratory data analysis notebook
- `enron_eda.html` — HTML export of the EDA notebook
- `enron_network_monthly.ipynb` — Q1: monthly network metrics, workload and before/after each 2001 event (Spark)
- `enron_poi.ipynb` — Q2: do Persons of Interest communicate differently? (Spark)
- `figures/` — charts exported for the presentation

## Planned Work

1. **Communication network and workload**: Analyze who emailed whom, how communication patterns changed over time, and how workload indicators such as response times and after-hours email activity shifted around key events.
2. **Person of Interest (POI) communication patterns**: Compare the network positions, response behavior, and language of people labeled as POIs with those of other employees.
3. **Semantic search**: Build a tool that retrieves relevant Enron emails and their conversation threads from natural-language queries.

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

**How to run.** Run it on an EC2 instance with `LabInstanceProfile` attached and 8 GB of swap. Install with `pip install pyspark pandas pyarrow matplotlib vaderSentiment networkx scipy scikit-learn`, then execute with `jupyter nbconvert --to notebook --execute --inplace enron_poi.ipynb`. A full run takes about 8 minutes on a t3.large in Spark local mode. Settings are at the top of the notebook: `TEST_LIMIT` runs a quick test, and `UPLOAD_TO_S3` controls uploading.

**Known limits.**
- Only 11 of the 28 POIs sent enough email to compare.
- A reply is only visible if one side's mailbox is in the corpus.
- Personal alias addresses (e.g. `lavorato@` vs. `john.lavorato@`) are not merged, except for POIs.
- The S3 copies of `replies/` and `people/` are from the first run, before mailbox owners were matched by name and automated accounts were removed. They will be refreshed once our accounts can delete in the bucket.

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

**How to run.** Same setup as `enron_poi.ipynb`, which must run first so its `replies` table exists. A full run takes about 3 minutes.

## Timestamp note (affects send-time measures)

Emails from before Enron's 2001 move to Outlook were stored with seconds always `:00` and a clock shifted by several hours. They peak at 4–5 am Houston time, against 10–11 am for emails with exact timestamps. These pre-Outlook emails are 100% of the 2000 data and fade out between April and August 2001. Counting them makes after-hours email look like it fell from about 55% to 15% during 2001, when it was steady at about 13–16%. So all after-hours and weekend measures (Q1 and Q2) use only exact-timestamp emails, and the monthly trends for them start in April 2001. Reply times are less affected, because both emails in a pair usually come from the same system. The EDA notebook's send-time heatmap predates this fix.

## to be updated ...
