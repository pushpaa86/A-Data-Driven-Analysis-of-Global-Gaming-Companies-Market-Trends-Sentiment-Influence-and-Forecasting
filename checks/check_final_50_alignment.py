import pandas as pd

# === File paths ===
reviews_path = r"C:\Disertation\reviews\combined_reviews_50_games_final.csv"
master_path = r"C:\Disertation\games50_master_final_updated.csv"

# === Helper to safely load a file ===
def safe_read(path):
    try:
        return pd.read_csv(path, encoding="utf-8", on_bad_lines="skip", engine="python")
    except Exception as e:
        print(f"⚠️ UTF-8 failed for {path}: {e}\nTrying latin1...")
        return pd.read_csv(path, encoding="latin1", on_bad_lines="skip", engine="python")

# === Load datasets ===
print("🔄 Loading both datasets...\n")
reviews = safe_read(reviews_path)
master = safe_read(master_path)

# === Normalize column names ===
reviews.columns = reviews.columns.map(str)
master.columns = master.columns.map(str)

# --- Find Game_Name columns ---
rev_col = next((c for c in reviews.columns if "game" in c.lower()), reviews.columns[-1])
mast_col = next((c for c in master.columns if "game" in c.lower()), master.columns[-1])

# --- Clean and lowercase names ---
reviews_games = set(reviews[rev_col].astype(str).str.strip().str.lower().dropna().unique())
master_games = set(master[mast_col].astype(str).str.strip().str.lower().dropna().unique())

# --- Compare ---
common = sorted(list(reviews_games & master_games))
missing_in_reviews = sorted(list(master_games - reviews_games))
missing_in_master = sorted(list(reviews_games - master_games))

# === Summary ===
print("📊 === FINAL GAME ALIGNMENT CHECK ===")
print(f"🎮 Games in Master:  {len(master_games)}")
print(f"🧾 Games in Reviews: {len(reviews_games)}")
print(f"✅ Common Games:     {len(common)}")
print(f"⚠️ Missing in Reviews: {len(missing_in_reviews)}")
print(f"⚠️ Missing in Master:  {len(missing_in_master)}")

# === Detailed lists ===
if missing_in_reviews:
    print("\n🚧 Games missing in reviews file:")
    for i, g in enumerate(missing_in_reviews, 1):
        print(f"{i:02d}. {g.title()}")

if missing_in_master:
    print("\n🧩 Games missing in master file:")
    for i, g in enumerate(missing_in_master, 1):
        print(f"{i:02d}. {g.title()}")

if common:
    print("\n✅ Games present in both files:")
    for i, g in enumerate(common, 1):
        print(f"{i:02d}. {g.title()}")
