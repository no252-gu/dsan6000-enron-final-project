# Enron Email Corpus Analysis

**DSAN 6000 · Big Data and Cloud Computing**  
**Team:** Noelle Martell, Nkemdibe Okweye, and Hillary Metcheka

## Project Overview

We use the Enron Email Corpus to explore how employees communicated during the company’s collapse. Our project combines an analysis of the email network, a comparison of communication patterns among people identified as Persons of Interest (POIs), and a semantic search tool for exploring the emails.

## Repository Contents

- `ingest_enron.py` — Data ingestion script
- `enron_eda.ipynb` — Exploratory data analysis notebook
- `enron_eda.html` — HTML export of the EDA notebook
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
  - send times: after hours and weekends, on a Houston clock
  - language: VADER sentiment, hedging and secrecy terms per 1,000 words

The notebook then compares POIs with other mailbox owners and other employees using Mann-Whitney tests with Benjamini-Hochberg correction. It also tests whether logistic regression and random forest models can flag POIs, using repeated stratified cross-validation and precision/recall metrics.

**Findings.**
- POIs were network hubs. They heard from a median of 195 people, against 131 for other mailbox owners and 56 for other employees.
- Their own emails went unanswered more often (95% vs. 92% vs. 88%), they answered less (4% vs. 10% vs. 8%), and they emailed more on weekends.
- Their language was no different: no significant gap in sentiment, hedging, or secrecy terms.
- The best classifier reaches an average precision of 0.13, against a 0.01 random baseline. It places 2 of the 11 POIs in its top 11, and its other top picks are mostly senior executives.
- These patterns describe role and behavior, not intent or guilt.

**How to run.** Run it on an EC2 instance with `LabInstanceProfile` attached and 8 GB of swap. Install with `pip install pyspark pandas pyarrow matplotlib vaderSentiment networkx scipy scikit-learn`, then execute with `jupyter nbconvert --to notebook --execute --inplace enron_poi.ipynb`. A full run takes about 8 minutes on a t3.large in Spark local mode. Settings are at the top of the notebook: `TEST_LIMIT` runs a quick test, and `UPLOAD_TO_S3` controls uploading.

**Known limits.**
- Only 11 of the 28 POIs sent enough email to compare.
- A reply is only visible if one side's mailbox is in the corpus.
- Personal alias addresses (e.g. `lavorato@` vs. `john.lavorato@`) are not merged, except for POIs.
- The S3 copies of `replies/` and `people/` are from the first run, before mailbox owners were matched by name and automated accounts were removed. They will be refreshed once our accounts can delete in the bucket.

## to be updated ...
