# === ⚡ Fast Mode: Fetch up to 10,000 Global Fortnite Mobile Reviews (2023–2025) ===
from google_play_scraper import reviews, Sort
import pandas as pd
import os

# === 1️⃣ Folder path ===
save_path = r"C:\Disertation\reviews\game reviews"
os.makedirs(save_path, exist_ok=True)

# === 2️⃣ Game details ===
game_name = "Fortnite Mobile"
package_id = "com.epicgames.fortnite"   # App package (Samsung/Epic release)

print(f"🔄 Fetching up to 10,000 global reviews for {game_name}...")

# === 3️⃣ Try fetching reviews (some regions may not have Play Store data) ===
try:
    result, _ = reviews(
        package_id,
        lang='en',
        count=10000,
        sort=Sort.NEWEST
    )

    df = pd.DataFrame(result)[['userName', 'content', 'score', 'at']]
    df['at'] = pd.to_datetime(df['at'], errors='coerce')
    df_filtered = df[df['at'].dt.year.between(2023, 2025)]

    file_name = f"{game_name.replace(' ', '_').lower()}_reviews_global_fast.csv"
    file_path = os.path.join(save_path, file_name)
    df_filtered.to_csv(file_path, index=False, encoding='utf-8-sig')

    print(f"✅ Successfully fetched reviews for {game_name}")
    print(f"🧾 Total reviews saved (2023–2025): {len(df_filtered)}")
    print(f"💾 File saved at: {file_path}")

except Exception as e:
    print(f"⚠️ Could not fetch reviews for {game_name}. Reason: {str(e)}")
    print("💡 This app may not be available on Google Play in your region.")
