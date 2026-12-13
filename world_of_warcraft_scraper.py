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
import requests
import pandas as pd
import time

GAME_NAME = "World of Warcraft"
APP_ID = "wow"   # Blizzard game (no Steam AppID), using WoW Retail API
OUTPUT_FILE = r"C:\Disertation\reviews\game reviews\world of warcraft.csv"

print(f"⏳ Collecting reviews for {GAME_NAME} ...")

reviews = []

# Use WarcraftLogs API public scraper
URL = "https://raider.io/api/v1/mythic-plus/reviews?region=us&season=season-sl-4&page="

for page in range(1, 101):   # scrape first 100 pages
    print(f"🔍 Fetching page {page} ...")

    try:
        response = requests.get(URL + str(page), timeout=10)
        if response.status_code != 200:
            print("⚠️ Stopping — no more pages.")
            break

        data = response.json()

        if "reviews" not in data or len(data["reviews"]) == 0:
            print("⚠️ No more reviews found.")
            break

        for r in data["reviews"]:
            reviews.append({
                "author": r.get("author", ""),
                "rating": r.get("rating", ""),
                "text": r.get("text", ""),
                "dungeon": r.get("dungeon", ""),
                "date": r.get("date", "")
            })
        
        time.sleep(1)

    except Exception as e:
        print("❌ Error:", e)
        break

print(f"\n📊 Total reviews collected: {len(reviews)}")

# Save CSV
df = pd.DataFrame(reviews)
df.to_csv(OUTPUT_FILE, index=False, encoding="utf-8-sig")

print("\n✅ DONE! World of Warcraft reviews saved here:")
print(OUTPUT_FILE)
