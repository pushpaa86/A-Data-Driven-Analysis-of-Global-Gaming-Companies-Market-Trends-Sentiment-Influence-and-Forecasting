import os
import pandas as pd
from google_play_scraper import reviews, Sort

# --------------------------------------------------
# 1. Set folder path to store reviews
# --------------------------------------------------
save_path = r"C:\Disertation\reviews\game_reviews"
os.makedirs(save_path, exist_ok=True)

# --------------------------------------------------
# 2. Game Information (CHANGE THESE FOR EACH GAME)
# --------------------------------------------------
game_name = "Roblox"
package_id = "com.roblox.client"    # Google Play Store package ID

print(f"\n🔍 Fetching up to 10,000 recent reviews for: {game_name} ...")

# --------------------------------------------------
# 3. Fetch reviews in batches from Google Play
# --------------------------------------------------
result, _ = reviews(
    package_id,
    lang='en',                      # English reviews only
    count=10000,                    # Fetch 10,000 newest reviews
    sort=Sort.NEWEST                # Sort by most recent first
)

# --------------------------------------------------
# 4. Convert raw JSON into DataFrame
# --------------------------------------------------
df = pd.DataFrame(result)[['userName', 'content', 'score', 'at']]
df['at'] = pd.to_datetime(df['at'], errors='coerce')

# --------------------------------------------------
# 5. Optional: Filter reviews 2023–2025
# --------------------------------------------------
df_filtered = df[df['at'].dt.year.between(2023, 2025)]

# --------------------------------------------------
# 6. Save dataset as CSV
# --------------------------------------------------
file_name = f"{game_name.lower().replace(' ', '_')}_reviews_global_fast.csv"
file_path = os.path.join(save_path, file_name)

df_filtered.to_csv(file_path, index=False, encoding='utf-8-sig')

# --------------------------------------------------
# 7. Summary Output
# --------------------------------------------------
print(f"\n✅ Successfully fetched reviews for: {game_name}")
print(f"📌 Total reviews saved (2023–2025): {len(df_filtered)}")
print(f"📁 File saved at: {file_path}\n")
