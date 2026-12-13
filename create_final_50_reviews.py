import os
import pandas as pd
import re

reviews_folder = r"C:\Disertation\reviews\game reviews"
output_file = r"C:\Disertation\reviews\final_50_game_reviews.csv"

final_games = [
"8 Ball Pool","Angry Birds","Apex Legends","Batman Arkham City","Bubble Shoot",
"Call Of Duty","Call Of Duty Warzone","Candy Crush Saga","Chess","Clash Royale",
"Clash Of Clans","Criminal Case","Doctor Driving","Ea Sports Fc Mobile","Fallout",
"Football Manager","Fortnite Mobile","Garena Free Fire Max","Genshin Impact",
"Honor Of Kings","League Of Legends","Line Rider","Ludo King","Minecraft",
"Monopoly Go","Need For Speed","Pubg Mobile","Resident Evil","Roblox",
"Rocket League","Subway Surfers","Sudoku","Super Mario Run","Temple Run",
"The Jungle Book","Truck Simulator","Up Beat","Zombie Fight","Counter Strike 2",
"Tekken","Pokemon Go","Hill Climb Racing 2","Brawl Stars","Stumble Guys",
"Asphalt 9 Legends","Dead Trigger 2","Bgmi","Valorant","Plants Vs Zombies"
]

def norm(text):
    return re.sub(r"[^a-z0-9]", "", text.lower())

norm_final = {norm(g): g for g in final_games}

csv_files = [f for f in os.listdir(reviews_folder) if f.endswith(".csv")]

all_reviews = []

print("\n🔍 Collecting review data...\n")

for file in csv_files:
    clean_file = norm(file)

    for key_norm, proper_name in norm_final.items():
        if key_norm in clean_file:
            try:
                path = os.path.join(reviews_folder, file)
                df = pd.read_csv(path, encoding="latin1", on_bad_lines="skip", engine="python")

                # Fix columns if merged
                if len(df.columns) == 1:
                    df = df[df.columns[0]].str.split("\t", expand=True)

                # Assign correct column names
                cols = ["userName", "content", "score", "at"]
                df = df.iloc[:, :4]
                df.columns = cols

                df["Game_Name"] = proper_name
                all_reviews.append(df)

                print(f"✅ Added {proper_name} ({len(df)} reviews) from {file}")

            except Exception as e:
                print(f"⚠️ Could not read {file}: {e}")
            break

if all_reviews:
    final_df = pd.concat(all_reviews, ignore_index=True)
    final_df.to_csv(output_file, index=False, encoding="utf-8-sig")

    print("\n🎉 FINAL 50-GAME REVIEW FILE CREATED!")
    print(f"📁 Saved at: {output_file}")
    print(f"📊 Total reviews: {len(final_df):,}")
    print(f"🎮 Unique games: {final_df['Game_Name'].nunique()}")
else:
    print("❌ No matching review files found.")
