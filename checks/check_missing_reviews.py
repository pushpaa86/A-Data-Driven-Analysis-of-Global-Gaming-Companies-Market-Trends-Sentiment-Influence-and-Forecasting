import pandas as pd

# === Step 1: Load your master game list ===
games_master_path = r"C:\Disertation\games50_master_final.csv"
reviews_path = r"C:\Disertation\reviews\combined_reviews_50_games.csv"

print("🔍 Loading datasets...")

# --- Load datasets ---
games_master = pd.read_csv(games_master_path)
reviews = pd.read_csv(
    reviews_path,
    encoding="latin1",
    on_bad_lines="skip",
    engine="python"
)

# === Step 2: Normalize game names ===
games_master_names = set(games_master["Game_Name"].str.strip().str.lower().unique())
review_names = set(reviews["Game_Name"].astype(str).str.strip().str.lower().unique())

# === Step 3: Compare ===
missing_in_reviews = sorted(list(games_master_names - review_names))
present_in_both = sorted(list(games_master_names & review_names))

# === Step 4: Show summary ===
print("\n📊 --- GAME REVIEW COVERAGE REPORT ---")
print("✅ Total Games in Master:", len(games_master_names))
print("✅ Total Games in Reviews:", len(review_names))
print("✅ Games with Reviews:", len(present_in_both))
print("⚠️ Games Missing Reviews:", len(missing_in_reviews))

print("\n🎮 Games Missing Reviews:")
if missing_in_reviews:
    for i, name in enumerate(missing_in_reviews, 1):
        print(f"{i:02d}. {name.title()}")
else:
    print("✅ All games from the master list have review data!")

print("\n✅ Games With Reviews:")
for i, name in enumerate(present_in_both, 1):
    print(f"{i:02d}. {name.title()}")

# === Step 5 (Optional): Save summary to CSV ===
output_path = r"C:\Disertation\games_review_coverage.csv"
pd.DataFrame({
    "Games_With_Reviews": sorted(present_in_both),
    "Missing_Games": missing_in_reviews + [""] * (len(present_in_both) - len(missing_in_reviews))
}).to_csv(output_path, index=False, encoding="utf-8-sig")

print(f"\n💾 Summary saved to: {output_path}")
