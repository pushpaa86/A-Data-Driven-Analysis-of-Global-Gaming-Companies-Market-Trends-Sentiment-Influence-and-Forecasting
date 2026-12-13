import os
import pandas as pd
from dateutil import parser

# === PATHS ===
BASE = r"C:\Disertation"
MASTER_DATA = os.path.join(BASE, "games30_cleaned.csv")
RAW_DIR = os.path.join(BASE, "reviews", "raw")
OUT_DIR = os.path.join(BASE, "reviews", "processed")
OUT_FILE = os.path.join(OUT_DIR, "game_reviews_detailed.csv")

RAW_FILES = [
    os.path.join(RAW_DIR, "steam_game_reviews.csv"),
    os.path.join(RAW_DIR, "steam_reviews.csv")
]

os.makedirs(OUT_DIR, exist_ok=True)

# Load game list
def load_master_games(master_csv):
    df = pd.read_csv(master_csv)
    return set(df["Game_Name"].dropna().unique().tolist())

valid_games = load_master_games(MASTER_DATA)

def to_month_start(d):
    try:
        dt = parser.parse(str(d))
        return f"{dt.year}-{dt.month:02d}-01"
    except:
        return None

def clean_text(txt):
    if txt is None:
        return ""
    return str(txt).strip()

# Streaming-based review processor
def process_large_file(filepath, source_hint, chunk_size=50000):
    print(f"🔄 Processing in chunks: {filepath}")
    
    results = []
    for chunk in pd.read_csv(filepath, chunksize=chunk_size, low_memory=False, encoding="utf-8", on_bad_lines="skip"):
        # Identify likely columns
        cols = [c.lower() for c in chunk.columns]
        if "review_text" in cols:
            review_col = chunk.columns[cols.index("review_text")]
        elif "review" in cols:
            review_col = chunk.columns[cols.index("review")]
        else:
            continue  # Skip irrelevant chunks

        # Standardize fields
        chunk["Game_Name"] = chunk.get("Game_Name") or chunk.get("title") or chunk.get("app_name")
        chunk["Date"] = chunk.get("Date") or chunk.get("review_date") or chunk.get("created_at")
        chunk["Review_Text"] = chunk[review_col]
        chunk["User_Score"] = pd.to_numeric(chunk.get("user_score") or chunk.get("rating") or chunk.get("score"), errors="coerce")
        chunk["Platform"] = chunk.get("platform") or chunk.get("device")
        chunk["Source"] = source_hint

        # Filter relevant games
        chunk = chunk[chunk["Game_Name"].isin(valid_games)]
        if chunk.empty:
            continue

        # Clean & transform
        chunk["Review_Text"] = chunk["Review_Text"].apply(clean_text)
        chunk["Date"] = chunk["Date"].apply(to_month_start)
        chunk = chunk.dropna(subset=["Date", "Review_Text"])

        # Keep limited columns
        chunk = chunk[["Game_Name", "Date", "Review_Text", "User_Score", "Source", "Platform"]]
        results.append(chunk)
        print(f"✅ Processed chunk with {len(chunk)} reviews")

    if results:
        return pd.concat(results, ignore_index=True)
    else:
        return pd.DataFrame()

def main():
    all_reviews = pd.DataFrame()
    for f in RAW_FILES:
        if os.path.isfile(f):
            df_chunked = process_large_file(f, os.path.basename(f))
            all_reviews = pd.concat([all_reviews, df_chunked], ignore_index=True)

    if all_reviews.empty:
        print("❌ No reviews extracted for selected games.")
    else:
        all_reviews.to_csv(OUT_FILE, index=False)
        print(f"🎉 DONE! Processed reviews saved to: {OUT_FILE}")
        print(all_reviews.head())

if __name__ == "__main__":
    main()
