# C:\Disertation\process_steam_reviews_chunks.py
import os
import sys
import pandas as pd

# --- Paths ---
BASE = r"C:\Disertation"
MASTER = os.path.join(BASE, "games30_cleaned.csv")
RAW = os.path.join(BASE, "reviews", "raw", "steam_reviews.csv")  # the big file with timestamp_created
OUT_DIR = os.path.join(BASE, "reviews", "processed")
OUT = os.path.join(OUT_DIR, "steam_reviews_final_2023_2025.csv")

# Make sure we can import your function file in the same folder
sys.path.append(BASE)
from calculate_sentiment_score import calculate_sentiment_score  # already created by you

os.makedirs(OUT_DIR, exist_ok=True)

# Load the 30-game list
master = pd.read_csv(MASTER, usecols=["Game_Name"])
valid_games = set(master["Game_Name"].dropna().unique().tolist())

# If output exists from a previous run, remove it so we write a fresh file
if os.path.isfile(OUT):
    os.remove(OUT)

# Columns we need from the giant raw file
USECOLS = [
    "review",
    "app_name",
    "timestamp_created",
    "language",
    "votes_helpful",
    "weighted_vote_score",
]

# Helper: write header only for the first chunk
written_header = False

# Process in chunks to avoid OOM
CHUNK = 100_000  # safe for 3–4 GB files; adjust smaller if needed

print("🔄 Processing raw Steam reviews in chunks…")
print(f"   Source: {RAW}")
print(f"   Output: {OUT}")

chunks_processed = 0
rows_written = 0

for chunk in pd.read_csv(RAW, usecols=USECOLS, chunksize=CHUNK, low_memory=True):
    chunks_processed += 1

    # Basic cleaning
    chunk = chunk.dropna(subset=["review", "app_name", "timestamp_created"])

    # (Optional) keep English only if column exists
    if "language" in chunk.columns:
        chunk = chunk[chunk["language"].str.lower() == "english"]

    # Convert unix timestamp -> YYYY-MM
    chunk["Date_Month"] = pd.to_datetime(
        chunk["timestamp_created"], unit="s", errors="coerce"
    ).dt.to_period("M").astype(str)

    # Keep 2023–2025
    chunk = chunk[chunk["Date_Month"].between("2023-01", "2025-12")]

    # Filter to your 30 games
    chunk = chunk[chunk["app_name"].isin(valid_games)]

    if chunk.empty:
        print(f"   • Chunk {chunks_processed}: 0 kept (after filters)")
        continue

    # Compute sentiment
    chunk["Sentiment_Score"] = chunk["review"].apply(calculate_sentiment_score)

    # Final shape
    chunk = chunk.rename(columns={"app_name": "game_name"})
    out_cols = ["game_name", "review", "Date_Month", "Sentiment_Score"]
    chunk = chunk[out_cols]

    # Write (append mode)
    chunk.to_csv(OUT, index=False, mode="a", header=not written_header, encoding="utf-8")
    written_header = True
    rows_written += len(chunk)

    print(f"   • Chunk {chunks_processed}: wrote {len(chunk):,} rows (total {rows_written:,})")

print("\n✅ DONE!")
print(f"📄 File saved: {OUT}")
print(f"📊 Total rows written: {rows_written:,}")
