# === 🌍 Fetch Metacritic User Reviews for World of Warcraft (2023–2025) ===
import os
import requests
import pandas as pd
from bs4 import BeautifulSoup
from datetime import datetime

# === 1️⃣ Folder Setup ===
save_path = r"C:\Disertation\reviews\game reviews"
os.makedirs(save_path, exist_ok=True)

# === 2️⃣ Game Details ===
game_name = "World of Warcraft"
base_url = "https://www.metacritic.com/game/pc/world-of-warcraft/user-reviews?page="

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/120.0.0.0 Safari/537.36"
}

print(f"🔄 Fetching Metacritic reviews for {game_name}...")

all_reviews = []

# === 3️⃣ Loop through multiple pages ===
for page in range(0, 10):  # Adjust range for more reviews
    url = base_url + str(page)
    response = requests.get(url, headers=headers)
    if response.status_code != 200:
        break

    soup = BeautifulSoup(response.text, "html.parser")
    review_blocks = soup.find_all("div", class_="review pad_top1")

    for block in review_blocks:
        content = block.find("span", class_="blurb blurb_expanded")
        if not content:
            content = block.find("div", class_="review_body")
        text = content.get_text(strip=True) if content else ""

        date_tag = block.find("div", class_="date")
        date_text = date_tag.get_text(strip=True) if date_tag else ""
        try:
            review_date = datetime.strptime(date_text, "%b %d, %Y")
        except:
            continue

        score_tag = block.find("div", class_="metascore_w user")
        score = int(score_tag.get_text(strip=True)) if score_tag else None

        all_reviews.append({
            "userName": "Metacritic User",
            "content": text,
            "score": score,
            "at": review_date
        })

print(f"📥 Total raw reviews fetched: {len(all_reviews)}")

# === 4️⃣ Convert to DataFrame and Filter by Year ===
df = pd.DataFrame(all_reviews)
df['at'] = pd.to_datetime(df['at'], errors='coerce')
df_filtered = df[df['at'].dt.year.between(2023, 2025)]

# === 5️⃣ Save File ===
file_name = f"{game_name.replace(' ', '_').lower()}_reviews_metacritic.csv"
file_path = os.path.join(save_path, file_name)
df_filtered.to_csv(file_path, index=False, encoding='utf-8-sig')

print(f"✅ Successfully fetched and filtered reviews for {game_name}")
print(f"🧾 Total reviews (2023–2025): {len(df_filtered)}")
print(f"💾 File saved at: {file_path}")
