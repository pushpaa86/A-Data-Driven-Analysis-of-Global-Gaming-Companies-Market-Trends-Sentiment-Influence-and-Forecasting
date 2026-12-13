import os
import pandas as pd

# -----------------------------
# FILE PATHS
# -----------------------------
pushpa_path = r"C:\Disertation\final\pushpa60.csv"
review_folder = r"C:\Disertation\reviews\game reviews"

print("\n🔍 Comparing pushpa60.csv with review folder...\n")

# -----------------------------
# Helper to clean names
# -----------------------------
def clean(name):
    return (
        str(name)
        .strip()
        .lower()
        .replace(":", "")
        .replace("-", " ")
        .replace("_", " ")
        .replace("!", "")
        .replace("  ", " ")
    )

# -----------------------------
# LOAD PUSHPA 60-GAME MASTER LIST
# -----------------------------
df = pd.read_csv(pushpa_path, encoding="latin1")

# detect column with “game”
game_col = next((c for c in df.columns if "game" in c.lower()), df.columns[0])

games_pushpa = sorted(df[game_col].dropna().map(clean).unique())
print(f"📌 Games in pushpa60.csv = {len(games_pushpa)}")

# -----------------------------
# LOAD REVIEW FOLDER
# -----------------------------
review_files = os.listdir(review_folder)

games_reviews = []
for f in review_files:
    if f.lower().endswith(".csv"):
        name = f.replace(".csv", "")
        games_reviews.append(clean(name))

games_reviews = sorted(set(games_reviews))
print(f"📌 Games in review folder = {len(games_reviews)}")

# -----------------------------
# COMPARE
# -----------------------------
set_pushpa = set(games_pushpa)
set_reviews = set(games_reviews)

matched = sorted(set_pushpa & set_reviews)
missing = sorted(set_pushpa - set_reviews)
extra = sorted(set_reviews - set_pushpa)

# -----------------------------
# RESULTS
# -----------------------------
print("\n==============================")
print("✅ MATCHING GAMES:", len(matched))
print("==============================")
for g in matched:
    print("  ✔", g)

print("\n==============================")
print("❌ MISSING IN REVIEWS:", len(missing))
print("==============================")
for g in missing:
    print("  -", g)

print("\n==============================")
print("⚠️ EXTRA IN REVIEW FOLDER:", len(extra))
print("==============================")
for g in extra:
    print("  +", g)
