"""Pull the result tables the report needs out of the executed notebooks' saved outputs.

The notebooks ran on EC2 against the S3 data mart; their outputs hold the final tables.
This script reads those outputs (no AWS access needed) and writes small CSVs to report/data/.
Run from the repo root:  python report/scripts/extract_data.py
"""
import io
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "report" / "data"
OUT.mkdir(parents=True, exist_ok=True)


def html_table(notebook, cell):
    nb = json.loads((ROOT / notebook).read_text())
    for out in nb["cells"][cell].get("outputs", []):
        html = out.get("data", {}).get("text/html")
        if html:
            df = pd.read_html(io.StringIO("".join(html)))[0]
            # drop the pandas index column, but keep an unnamed label column (e.g. the EDA summary)
            idx = [c for c in df.columns if str(c).startswith("Unnamed")
                   and pd.api.types.is_integer_dtype(df[c])]
            df = df.drop(columns=idx)
            return df.rename(columns={c: "item" for c in df.columns if str(c).startswith("Unnamed")})
    raise ValueError(f"no table in {notebook} cell {cell}")


def search_results(cell, query):
    df = html_table("semantic_search.ipynb", cell)
    df.insert(0, "rank", range(1, len(df) + 1))
    df.insert(0, "query", query)
    return df


tables = {
    "eda_quality": html_table("enron_eda.ipynb", 8),
    "network_monthly": html_table("enron_network_monthly.ipynb", 7),
    "workload_monthly": html_table("enron_network_monthly.ipynb", 11),
    "event_tests": html_table("enron_network_monthly.ipynb", 14),
    "poi_features": html_table("enron_poi.ipynb", 18),
    "poi_models": html_table("enron_poi.ipynb", 21),
    "poi_ranking": html_table("enron_poi.ipynb", 23),
}
queries = {
    11: "moving losses off the books",
    12: "California energy crisis and electricity prices",
    13: "worried about the stock price and the company's future",
    14: "shred or delete documents",
    16: "special purpose entities and partnerships to hide debt (POIs only)",
}
tables["search_results"] = pd.concat([search_results(c, q) for c, q in queries.items()], ignore_index=True)

for name, df in tables.items():
    df.to_csv(OUT / f"{name}.csv", index=False)
    print(f"{name:18s} {df.shape}")
