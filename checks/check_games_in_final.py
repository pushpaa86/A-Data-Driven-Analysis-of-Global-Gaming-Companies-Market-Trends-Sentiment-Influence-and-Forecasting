# === 📋 View All Unique Games in Final 60 Master File ===
import pandas as pd

# === 1️⃣ Path to Final Combined File ===
final_file = r"C:\Disertation\games60_master_final.csv"

# === 2️⃣ Load File ===
df = pd.read_csv(final_file)

# === 3️⃣ Show Unique Game Names ===
if "Game_Name" not in df.columns:
    print("⚠️ 'Game_Name' column not found in dataset.")
else:
    game_list = sorted(df["Game_Name"].dropna().unique().tolist())
    
    print(f"🎯 Total unique games found: {len(game_list)}\n")
    print("📋 Games included in the final file:\n")
    
    for i, name in enumerate(game_list, start=1):
        print(f"{i:02d}. {name}")

    # Optionally save the list to a file
    output_path = r"C:\Disertation\final_games_list.csv"
    pd.DataFrame({"Game_Name": game_list}).to_csv(output_path, index=False)
    print(f"\n💾 Game list saved to: {output_path}")
