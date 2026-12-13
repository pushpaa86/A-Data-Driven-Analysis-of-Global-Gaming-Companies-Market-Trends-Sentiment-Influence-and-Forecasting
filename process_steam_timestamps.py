import pandas as pd

# ============================
# CONFIGURATION
# ============================
file2 = r"C:\Disertation\reviews\raw\steam_reviews.csv"  # Raw steam data
out2 = r"C:\Disertation\reviews\processed\steam_reviews_date_processed.csv"  # Output file

print("🔄 Loading raw Steam reviews with timestamp...")

try:
    df2 = pd.read_csv(file2, usecols=["review", "app_name", "timestamp_created"], low_memory=False)
except Exception as e:
    print("❌ ERROR while loading file:", e)
    exit()

print("✅ File loaded successfully!")
print("📌 Columns detected:", df2.columns.tolist())

print("\n⏳ Converting timestamp column to YYYY-MM format...")
df2["Date_Month"] = pd.to_datetime(df2["timestamp_created"], unit='s', errors='coerce').dt.strftime('%Y-%m')

print("🔄 Renaming 'app_name' to 'game_name'...")
df2.rename(columns={"app_name": "game_name"}, inplace=True)

print("🧹 Removing invalid date entries...")
df2 = df2.dropna(subset=["Date_Month"])

# ✅ Save processed version
df2.to_csv(out2, index=False)
print("\n✅ DONE! Processed timestamp file saved to:", out2)
print("📊 Total valid rows:", len(df2))

print("\n📌 Preview of saved file:")
print(df2.head())