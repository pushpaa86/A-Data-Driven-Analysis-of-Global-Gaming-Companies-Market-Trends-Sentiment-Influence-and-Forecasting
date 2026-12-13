from google_play_scraper import reviews, Sort
import pandas as pd

app_id = "com.dreamgames.royalmatch"   # Royal Match official Google Play ID

all_reviews = []
cursor = None
total_to_scrape = 5000   # you can increase this number

print("⏳ Scraping Royal Match reviews...")

while len(all_reviews) < total_to_scrape:
    batch, cursor = reviews(
        app_id,
        lang="en",
        country="us",
        sort=Sort.NEWEST,
        count=200,
        continuation_token=cursor
    )

    if not batch:
        break

    all_reviews.extend(batch)
    print("Collected:", len(all_reviews))

df = pd.DataFrame(all_reviews)

output_path = r"C:\Disertation\reviews\game reviews\Royal Match.csv"
df.to_csv(output_path, index=False, encoding="utf-8-sig")

print("\n🎉 DONE! Saved at:")
print(output_path)
print("📊 Total reviews:", len(df))
