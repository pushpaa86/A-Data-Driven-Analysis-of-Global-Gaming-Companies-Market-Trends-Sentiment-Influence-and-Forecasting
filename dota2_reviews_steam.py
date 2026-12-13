# === ⚔️ Fetch Steam Reviews for Dota 2 (2023–2025) ===
import requests
import pandas as pd
import os
from datetime import datetime

# === 1️⃣ Folder Setup ===
save_path = r"C:\Disertation\reviews\game reviews"
os.makedirs(save_path, exist_ok=True)

# === 2️⃣ Game Details ===
game_name = "Dota 2"
appid = 570  # Official Steam App ID for Dota 2

print(f"🔄 Fetching Steam reviews for {game_name}...")

# === 3️⃣ Steam API Review Fetch Loop ===
url = f"https://store.steampowered.com/appreviews/{appid}?json=1&num_per_page=100"
all_reviews = []
cursor = "*"

while True:
    response = requests.get(url + f"&cursor={cursor}")
    data = response.json()
    reviews_batch = data.get("reviews", [])
    if not reviews_batch:
        break
    all_reviews.extend(reviews_batch)
    cursor = data.get("cursor", "")
    if len(all_reviews) >= 5000:  # Limit to manageable size
        break

# === 4️⃣ Process and Clean Reviews ===
if all_reviews:
    df = pd.DataFrame([{
        "userName": r.get("author", {}).get("steamid", ""),
        "content": r.get("review", ""),
        "score": 5 if r.get("voted_up") else 1,  # 5 = positive, 1 = negative
        "at": datetime.utcfromtimestamp(r.get("timestamp_created", 0))
    } for r in all_reviews])

    # Convert timestamps to datetime and filter by year
    df["at"] = pd.to_datetime(df["at"], errors="coerce")
    df_filtered = df[df["at"].dt.year.between(2023, 2025)]

    # === 5️⃣ Save to CSV ===
    file_name = f"{game_name.replace(' ', '_').lower()}_reviews_steam.csv"
    file_path = os.path.join(save_path, file_name)
    df_filtered.to_csv(file_path, index=False, encoding="utf-8-sig")

    print(f"✅ {game_name}: saved {len(df_filtered)} reviews (2023–2025)")
    print(f"💾 File saved at: {file_path}")
else:
    print(f"⚠️ No reviews fetched for {game_name}. (Check network or API rate limit.)")
