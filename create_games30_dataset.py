# create_games30_dataset.py
# Paste into C:\Disertation\create_games30_dataset.py and run: py -3.11 create_games30_dataset.py

import pandas as pd
import numpy as np
from pathlib import Path

# Months Jan-2023 .. Oct-2025
months = pd.date_range(start="2023-01-01", end="2025-10-01", freq="MS").strftime("%Y-%m-%d").tolist()

# 30 games you provided (kept names exactly, with sensible company/genre/platform metadata)
games_info = [
    ("Angry Birds", "Rovio", "Casual", "Mobile", 2009, "Ads/In-App", 7.2, "Global", 0.6),
    ("Super Mario", "Nintendo", "Platformer", "Console", 1985, "Premium", 8.8, "Global", 0.9),
    ("DoctorDriving", "Unknown Studio", "Racing", "Mobile", 2016, "Ads/In-App", 6.5, "Global", 0.4),
    ("8 Ball Pool", "Miniclip", "Sports", "Mobile", 2010, "In-App", 7.5, "Global", 0.7),
    ("Call of Duty", "Activision", "Shooter", "Console/PC", 2003, "Premium/LiveOps", 8.0, "Global", 0.9),
    ("Shadow Fight", "Nekki", "Fighting", "Mobile", 2011, "In-App", 7.0, "Global", 0.6),
    ("Ludo", "Multiple", "Board", "Mobile", 2015, "Ads/In-App", 6.8, "Regional", 0.3),
    ("Subway Surfers", "SYBO", "Endless Runner", "Mobile", 2012, "Ads/In-App", 7.4, "Global", 0.6),
    ("Assassin's Creed Shadows", "Ubisoft", "Action-Adventure", "Console/PC", 2023, "Premium", 7.6, "Global", 0.8),
    ("Temple Run", "Imangi Studios", "Endless Runner", "Mobile", 2011, "Ads/In-App", 7.0, "Global", 0.5),
    ("Grand Theft Auto", "Rockstar", "Action-Adventure", "Console/PC", 1997, "Premium/LiveOps", 8.5, "Global", 0.95),
    ("Football Manager", "Sports Interactive", "Simulation", "PC", 2004, "Premium", 8.1, "Global", 0.7),
    ("Batman", "Warner Bros", "Action", "Console", 2004, "Premium", 7.4, "Global", 0.7),
    ("Fallout", "Bethesda", "RPG", "Console/PC", 1997, "Premium", 8.0, "Global", 0.85),
    ("World of Warcraft", "Blizzard", "MMO", "PC", 2004, "Subscription", 7.9, "Global", 0.95),
    ("Line Rider", "Kidz", "Casual", "Web/Mobile", 2006, "Ads", 6.0, "Regional", 0.2),
    ("Tekken 3", "Bandai Namco", "Fighting", "Console", 1997, "Premium", 7.8, "Global", 0.6),
    ("Zombie Fight", "Indie Studio", "Action", "Mobile", 2014, "Ads/In-App", 6.2, "Regional", 0.3),
    ("Up Beat", "Indie Music", "Music", "Mobile", 2018, "In-App", 6.7, "Regional", 0.35),
    ("The Jungle Book", "Disney", "Adventure", "Console/Mobile", 2013, "Premium", 6.9, "Regional", 0.5),
    ("Candy Crush", "King", "Puzzle", "Mobile", 2012, "In-App", 7.3, "Global", 0.95),
    ("Pokémon GO", "Niantic", "AR", "Mobile", 2016, "In-App", 7.6, "Global", 0.9),
    ("Minecraft", "Mojang", "Sandbox", "Multi", 2011, "Premium", 8.7, "Global", 0.98),
    ("Truck Simulator", "SCS Software", "Simulation", "PC", 2012, "Premium", 7.0, "Regional", 0.4),
    ("Need for Speed", "EA", "Racing", "Console/PC", 1994, "Premium", 7.2, "Global", 0.6),
    ("Sudoku", "Various", "Puzzle", "Mobile", 2005, "Ads", 6.5, "Regional", 0.2),
    ("Chess", "Various", "Board", "Multi", 1475, "Free/Premium", 7.0, "Global", 0.5),
    ("Bubble Shoot", "King/Indie", "Puzzle", "Mobile", 2010, "Ads/In-App", 6.3, "Regional", 0.3),
    ("Resident Evil", "Capcom", "Horror", "Console/PC", 1996, "Premium", 7.8, "Global", 0.7),
    ("Criminal Case", "Pretty Simple", "Hidden Object", "Mobile", 2012, "In-App", 6.4, "Regional", 0.35)
]

def infer_flags(platform, genre):
    cross = 1 if ("Multi" in platform or "/" in platform or "Console/PC" in platform) else 0
    esports = 1 if genre.lower() in ["shooter", "mmo", "sports", "fighting"] else 0
    return cross, esports

np.random.seed(42)
rows = []
for meta in games_info:
    game, company, genre, platform, release_year, monet_model, base_rating, region_focus, base_ip = meta
    cross, esports = infer_flags(platform, genre)
    # baseline MAU & ARPU by platform/genre
    if "Mobile" in platform or "In-App" in monet_model or "Ads" in monet_model:
        base_mau = np.random.uniform(5,80)
        arpu = np.random.uniform(0.2,2.5)
    elif "MMO" in genre or game in ["Minecraft", "World of Warcraft"]:
        base_mau = np.random.uniform(10,80)
        arpu = np.random.uniform(1.0,5.0)
    else:
        base_mau = np.random.uniform(1,40)
        arpu = np.random.uniform(0.5,3.0)
    content_cadence = round(np.clip(np.random.normal(loc=0.45, scale=0.15),0.05,0.98),2)
    monthly_trend = np.random.uniform(-0.02, 0.05)  # small growth/decline
    season_amp = np.random.uniform(0.02, 0.12)
    noise_scale = base_mau * 0.05

    for t, mon in enumerate(months):
        season = 1 + season_amp * np.sin(2 * np.pi * (t % 12) / 12)
        spike = 1.0 + (np.random.uniform(0.1, 0.6) if np.random.rand() < 0.02 else 0.0)
        mau = max(0.01, base_mau * (1 + monthly_trend)**t * season * spike + np.random.normal(0, noise_scale))
        revenue = mau * arpu
        rating = round(np.clip(base_rating + np.random.normal(0, 0.4), 1, 10), 2)
        ip_strength = round(np.clip(base_ip + np.random.normal(0, 0.12), 0.05, 1.0), 2)

        rows.append({
            "Date": mon,
            "Game_Name": game,
            "Company": company,
            "Genre": genre,
            "Platform": platform,
            "Release_Year": release_year,
            "Monetization_Model": monet_model,
            "User_Rating_1to10": rating,
            "Monthly_Active_Users_Millions": round(mau, 3),
            "Monthly_Revenue_USD_Millions": round(revenue, 3),
            "Region_Focus": region_focus,
            "Content_Cadence_0to1": round(np.clip(content_cadence + np.random.normal(0,0.05), 0.01, 1.0), 2),
            "CrossPlatform_01": cross,
            "Esports_01": esports,
            "IP_Strength_0to1": ip_strength
        })

df = pd.DataFrame(rows)

out_csv = Path(r"C:\Disertation\games30_monthly_2023_2025_additional.csv")
out_xlsx = Path(r"C:\Disertation\games30_monthly_2023_2025_additional.xlsx")
df.to_csv(out_csv, index=False)
df.to_excel(out_xlsx, index=False)

print("Saved files:")
print(out_csv)
print(out_xlsx)
print("\nPreview (first 8 rows):")
print(df.head(8).to_string(index=False))
