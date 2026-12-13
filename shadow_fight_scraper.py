from google_play_scraper import reviews, Sort
import pandas as pd
import time

# Google Play App ID for Shadow Fight 2
app_id = "com.nekki.shadowfight"

all_reviews = []
cursor = None
total_to_scrape = 10000   # change if needed

print("⏳ Scraping Shadow Fight reviews...\n")

while len(all_reviews) < total_to_scrape:
    try:
        batch, cursor = reviews(
            app_id,
            lang="en",
            country="us",
            sort=Sort.MOST_RELEVANT,
            count=200,
            continuation_token=cursor
        )
    except Exception as e:
        print("❌ Error:", e)
        time.sleep(2)
        continue

    if not batch:
        break

    all_reviews.extend(batch)
    print(f"Collected: {len(all_reviews)} reviews so far...")

    if cursor is None:
        break

# Convert to DataFrame
df = pd.DataFrame(all_reviews)

# Save file
output_path = r"C:\Disertation\reviews\game reviews\Shadow Fight.csv"
df.to_csv(output_path, index=False, encoding="utf-8-sig")

print("\n🎉 DONE! Shadow Fight reviews saved at:")
print(output_path)
print("📊 Total reviews collected:", len(df))
