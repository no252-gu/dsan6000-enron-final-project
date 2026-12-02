
"""
Question 3, steps 1-2: clean the Enron emails and turn each one into an embedding, using Spark.

Reads:   s3a://dsan6000-enron-mart-n2h/enron/messages/        (the clean table from the EDA)
Writes:  s3a://dsan6000-enron-mart-n2h/enron/embeddings/      (one row per email: metadata + 384-number vector)

The embedding model is all-MiniLM-L6-v2, the same one used in the Week 11 vector DB demo.
Spark splits the emails into partitions and embeds them in parallel (mapInPandas), loading
the model once per partition.

Usage (on EC2, inside tmux, with the venv active):
    python embed_emails.py --limit 2000     # quick test: 2,000 emails, a couple of minutes
    python embed_emails.py                  # full run: ~230K emails, roughly 45-90 min on a t3.large
                                            (on an 8 GB machine, add a swap file first)


"""
import argparse
import glob
import os
import re
import sys

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
EMBED_DIM = 384
MAX_CHARS = 1500          # keep the start of each email; the model only reads ~256 tokens anyway
MIN_WORDS = 3             # skip near-empty emails

DATA_MART = "dsan6000-enron-mart-n2h"
DEFAULT_INPUT = f"s3a://{DATA_MART}/enron/messages/"
DEFAULT_OUTPUT = f"s3a://{DATA_MART}/enron/embeddings/"

# Where quoted earlier messages / forwards start. Everything after the first match is dropped,
# so the same old text isn't embedded again in every reply.
QUOTE_RE = re.compile(
    r"(-{2,}\s*Original Message\s*-{2,}"
    r"|-{2,}\s*Forwarded by"
    r"|^\s*From:\s.*\n\s*(Sent|To|Date):"
    r"|^\s*>)",
    re.IGNORECASE | re.MULTILINE,
)


def clean_body(text):
    """Keep only the new part of an email: cut quoted replies, squash whitespace, truncate."""
    if not text:
        return ""
    m = QUOTE_RE.search(text)
    if m:
        text = text[: m.start()]
    text = re.sub(r"\s+", " ", text).strip()
    return text[:MAX_CHARS]


def hadoop_version():
    """Find the Hadoop version bundled with pyspark, so the S3 connector jar matches it."""
    import pyspark
    jars = glob.glob(os.path.join(os.path.dirname(pyspark.__file__), "jars", "hadoop-client-api-*.jar"))
    if not jars:
        sys.exit("Could not find pyspark's Hadoop jars to pick the right hadoop-aws version.")
    return re.search(r"hadoop-client-api-(.+)\.jar", os.path.basename(jars[0])).group(1)


def embed_partitions(batches):
    """Runs on the Spark workers: load the model once, then embed every batch of emails."""
    import numpy as np
    import pandas as pd

    if os.environ.get("ENRON_FAKE_EMBED"):          # only used for offline testing
        model = None
    else:
        import torch
        torch.set_num_threads(1)        # one thread per Spark task, so tasks don't fight over CPUs
        from sentence_transformers import SentenceTransformer
        model = SentenceTransformer(MODEL_NAME, device="cpu")
        model.max_seq_length = 256

    for pdf in batches:
        texts = pdf["text"].tolist()
        if model is None:
            rng = np.random.default_rng(0)
            vecs = rng.normal(size=(len(texts), EMBED_DIM)).astype("float32")
            vecs /= np.linalg.norm(vecs, axis=1, keepdims=True)
        else:
            vecs = model.encode(texts, batch_size=32, normalize_embeddings=True,
                                show_progress_bar=False).astype("float32")
        out = pdf.copy()
        out["embedding"] = list(vecs)
        yield out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--master", default="local[*]", help="Spark master (default: this machine)")
    ap.add_argument("--input", default=DEFAULT_INPUT)
    ap.add_argument("--output", default=DEFAULT_OUTPUT)
    ap.add_argument("--limit", type=int, default=0, help="only embed this many emails (quick test)")
    ap.add_argument("--partitions", type=int, default=64)
    args = ap.parse_args()

    if args.limit and args.output == DEFAULT_OUTPUT:
        args.output = f"s3a://{DATA_MART}/enron/embeddings_sample/"

    os.environ.setdefault("PYSPARK_PYTHON", sys.executable)   # workers use this same venv

    from pyspark.sql import SparkSession, functions as F, types as T

    builder = (
        SparkSession.builder.appName("EnronEmbeddings")
        .master(args.master)
        # memory-friendly settings for an 8 GB machine: a smaller Java heap (leaves room for the
        # Python workers running the model) and smaller input chunks
        .config("spark.driver.memory", "2g")
        .config("spark.sql.files.maxPartitionBytes", str(32 * 1024 * 1024))
        .config("spark.sql.shuffle.partitions", "64")
        .config("spark.sql.execution.arrow.maxRecordsPerBatch", "256")
        # pandas wrote the dates with nanosecond precision; read them as plain numbers and convert below
        .config("spark.sql.legacy.parquet.nanosAsLong", "true")
    )
    if args.input.startswith("s3a://") or args.output.startswith("s3a://"):
        # S3 connector matching pyspark's Hadoop version; credentials come from the EC2 LabInstanceProfile
        builder = builder.config("spark.jars.packages", f"org.apache.hadoop:hadoop-aws:{hadoop_version()}")
    spark = builder.getOrCreate()
    spark.sparkContext.setLogLevel("WARN")

    # ---- Step 1: read and clean -------------------------------------------------------------
    msgs = spark.read.parquet(args.input).select(
        "email_hash", "date", "sender", "to", "subject", "body", "mailbox", "folder", "attachment_only"
    )
    date_type = dict(msgs.dtypes)["date"]
    if date_type in ("bigint", "long"):        # nanoseconds since 1970 -> timestamp
        msgs = msgs.withColumn("date", F.timestamp_seconds(F.col("date") / F.lit(1_000_000_000)))
    total = msgs.count()

    clean_udf = F.udf(clean_body, T.StringType())
    docs = (
        msgs.filter(~F.col("attachment_only"))
        .withColumn("clean", clean_udf("body"))
        .withColumn("n_words", F.size(F.split(F.col("clean"), " ")))
        .filter(F.col("n_words") >= MIN_WORDS)
        # what the model sees: subject + cleaned body
        .withColumn("text", F.concat_ws(". ", F.coalesce(F.col("subject"), F.lit("")), F.col("clean")))
        .select("email_hash", "date", "sender", "to", "subject", "mailbox", "folder",
                F.substring("clean", 1, 400).alias("snippet"), "text")
    )
    if args.limit:
        docs = docs.limit(args.limit)
    docs = docs.repartition(args.partitions)

    # ---- Step 2: embed in parallel ----------------------------------------------------------
    out_schema = T.StructType(docs.schema.fields + [
        T.StructField("embedding", T.ArrayType(T.FloatType()))
    ])
    embedded = docs.mapInPandas(embed_partitions, schema=out_schema).drop("text")
    embedded.write.mode("overwrite").parquet(args.output)

    n = spark.read.parquet(args.output).count()
    print(f"\nEmails in clean table: {total:,}")
    print(f"Emails embedded (not attachment-only, at least {MIN_WORDS} words): {n:,}")
    print(f"Saved to {args.output}")
    spark.stop()


if __name__ == "__main__":
    main()
