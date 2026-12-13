import os
import pandas as pd

# === 1️⃣ Paths ===
games30_path = r"C:\Disertation\games30_cleaned.csv"
games_additional_path = r"C:\Disertation\games30_monthly_2023_2025_additional.csv"
reviews_folder = r"C:\Disertation\reviews\game reviews"
output_path = r"C:\Disertation\review_progress_summary.csv"

# === 2️⃣ Load your official game list (60 total) ===
df1 = pd.read_csv(games30_path)
df2 = pd.read_csv(games_additional_path)

# Combine unique game names
all_games = pd.concat([df1["Game_Name"], df2["Game_Name"]], ignore_index=True).drop_duplicates().sort_values()

# === 3️⃣ List review files that exist ===
if not os.path.exists(reviews_folder):
    print(f"❌ Reviews folder not found: {reviews_folder}")
    exit()

review_files = [f for f in os.listdir(reviews_folder) if f.endswith(".csv")]

# Clean up file names → Game name format
completed_games = []
for f in review_files:
    name = f.lower().replace("_reviews_global_fast.csv", "").replace("_reviews_steam.csv", "").replace(".csv", "")
    name = name.replace("_", " ").strip().title()
    completed_games.append(name)

# === 4️⃣ Compare sets ===
completed_set = set(completed_games)
all_set = set(all_games)
remaining = sorted(list(all_set - completed_set))

# === 5️⃣ Display Summary ===
print("📊 === REVIEW COLLECTION PROGRESS === 📊")
print(f"🎯 Target games: {len(all_games)}")
print(f"✅ Reviews collected: {len(completed_set)}")
print(f"⏳ Remaining: {len(remaining)}\n")

print("✅ Completed Games:\n")
for g in sorted(completed_set):
    print(f"   • {g}")

print("\n🚧 Still Missing:\n")
for g in remaining:
    print(f"   • {g}")

# === 6️⃣ Optional — Save results ===
summary_df = pd.DataFrame({
    "Completed_Games": sorted(completed_set),
    "Remaining_Games": remaining + [""] * (len(completed_set) - len(remaining))
})
summary_df.to_csv(output_path, index=False, encoding="utf-8-sig")

print(f"\n💾 Summary saved as: {output_path}")
