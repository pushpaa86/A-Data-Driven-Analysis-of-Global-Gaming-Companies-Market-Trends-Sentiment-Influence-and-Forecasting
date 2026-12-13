import os
import requests
import pandas as pd
from datetime import datetime
from calculate_sentiment_score import calculate_sentiment_score

# ========================== CONFIG ==========================
MASTER_FILE = r"C:\Disertation\games30_cleaned.csv"
OUT_FILE = r"C:\Disertation\reviews\processed\steam_reviews_2023_2025.csv"
STEAM_API_URL = "https://store.steampowered.com/appreviews/{appid}?json=1&filter=recent&language=english&num_per_page=100"
START_YEAR = 2023
END_YEAR = 2025
MAX_PAGES = 120  # 100 reviews per page
# ===========================================================

def fetch_reviews_for_app(appid, game_name):
    """Fetch reviews for a Steam app ID."""
    all_reviews = []
    cursor = "*"

    for page in range(MAX_PAGES):
        url = f"{STEAM_API_URL}&cursor={cursor}".replace("{appid}", str(appid))
        response = requests.get(url)

        if response.status_code != 200:
            print(f"⚠️ Failed to fetch page {page+1} for {game_name}")
            break

        data = response.json()
        reviews = data.get("reviews", [])
        if not reviews:
            break

        for r in reviews:
            try:
                ts = datetime.utcfromtimestamp(r["timestamp_created"])
                if START_YEAR <= ts.year <= END_YEAR:
                    sentiment = calculate_sentiment_score(r["review"])
                    all_reviews.append({
                        "game_name": game_name,
                        "review": r["review"],
                        "date": ts.strftime("%Y-%m"),
                        "Sentiment_Score": sentiment
                    })
            except Exception:
                continue

        cursor = data.get("cursor", "")
        if not cursor:
            break

    return pd.DataFrame(all_reviews)

def get_steam_app_ids():
    """Map game names to Steam AppIDs (manual mapping required)."""
    return {
        "Fortnite": None,  # Not available on Steam
        "Minecraft": None,
        "GTA V": 271590,
        "Red Dead Redemption 2": 1174180,
        "Cyberpunk 2077": 1091500,
        "Elden Ring": 1245620,
        "The Witcher 3": 292030,
        "Apex Legends": 1172470,
        "PUBG Mobile": None,
        "PUBG": 578080,
        # Add more where available on Steam
    }

def main():
    master_df = pd.read_csv(MASTER_FILE)
    valid_games = set(master_df["Game_Name"].unique())

    steam_app_ids = get_steam_app_ids()
    all_frames = []

    for game in valid_games:
        appid = steam_app_ids.get(game)
        if not appid:
            print(f"⏭️ Skipping (not available on Steam): {game}")
            continue

        print(f"🎮 Fetching reviews for {game} (AppID: {appid})...")
        df_game = fetch_reviews_for_app(appid, game)

        if df_game.empty:
            print(f"⚠️ No reviews found for {game}")
            continue

        # Keep top 3 reviews (longest text) per month
        df_game["length"] = df_game["review"].str.len()
        df_game = (
            df_game.sort_values(["date", "length"], ascending=[True, False])
            .groupby(["game_name", "date"])
            .head(3)
            .drop(columns="length")
        )
        all_frames.append(df_game)

    if not all_frames:
        print("❌ No Steam reviews collected.")
        return

    final_df = pd.concat(all_frames, ignore_index=True)
    final_df.to_csv(OUT_FILE, index=False)
    print(f"\n✅ DONE! Final review file saved to: {OUT_FILE}")
    print(f"📊 Total rows: {len(final_df)} | Games covered: {final_df['game_name'].nunique()}")

if __name__ == "__main__":
    main()
