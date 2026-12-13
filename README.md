# A Data-Driven Analysis of Global Gaming Companies: Market Trends, Sentiment Influence and Forecasting

MSc Data Science and Analytics dissertation project (University of Hertfordshire, 2026). Dissertation mark: 76% (Distinction).

**Interactive version:** https://pushpaa86.github.io (open the project card to explore the charts, rankings and forecasts without leaving the page).

## What this project asks

Do player reviews help explain how dominant a game is, and can review sentiment improve forecasts of a game's monthly active users?

## Short answers

- **Dominance ranking.** The Witcher 3 ranks first overall (0.893), then Elden Ring (0.882), Minecraft (0.820), Valorant (0.818) and Call of Duty: Warzone (0.810). The top nine games are the same in 2023, 2024 and 2025.
- **Sentiment vs users.** Across the 40 games with usable sentiment, 22 correlations are negative and 18 positive. 34 of 40 sit within ±0.15 of zero, and only 2 are statistically significant (Football Manager r = -0.43, p = 0.008; Super Mario r = +0.34, p = 0.043). Lag-1 correlations (last month's sentiment against this month's users) are not significant for any game.
- **Forecasting (test year 2025).** Holt's linear trend model had the lowest RMSE in all 5 games tested. Adding sentiment to an AR(1) model (ARX) was tested on Minecraft only and did not help (RMSE 2.79 against 1.73 for AR(1)).

| Game | AR(1) RMSE | ARX RMSE | Holt RMSE |
|---|---|---|---|
| The Witcher 3 | 0.55 | not run | 0.30 |
| Elden Ring | 0.08 | not run | 0.04 |
| Minecraft | 1.73 | 2.79 | 0.74 |
| Valorant | 0.58 | not run | 0.18 |
| Call of Duty: Warzone | 0.59 | not run | 0.43 |

## How the data was built

1. **Collection.** Player reviews were collected for 60 to 61 games, mainly from Steam (store API) and Google Play, with one Metacritic attempt. About 60 games were collected. Games with too few reviews, or reviews that added little value, were dropped, and 50 games were kept for the study (see `checks/` and `selected 50 games.txt`). The scrapers are in the repository root.
2. **Scale.** The processing log counts 1,038,270 reviews across 61 game files (about 1 million). Each game was scraped into its own file, then the files were combined. Most games stop at the newest 10,000 reviews; only a few very large games (for example Call of Duty, Ludo King, PUBG Mobile) have far more. See `data/aggregation_log.csv`.
3. **Sentiment.** Each review gets a score from 1 to 10, using Play Store or Steam ratings where they exist and a keyword and emoji rule (`calculate_sentiment_score.py`) otherwise. Scores are averaged per game per month (`aggregate_monthly_sentiment_allgames.py`).
4. **Dominance score.** Four min-max scaled parts with equal weights of 0.25: user rating, sentiment, monthly active users and IP strength (`dominance_score_calculation.py`).
5. **Analysis.** Per-game correlations, company-level summaries and forecasts (`users_correlation_table.py`, `company_analysis.py`, `manual_forecast_pipeline.py`).
6. **Forecasting.** Models are trained on data up to Dec 2024 and tested on Jan to Dec 2025: AR(1), ARX (AR(1) plus sentiment) and Holt's linear trend.

## Repository map

| Where | What |
|---|---|
| `data/` | The result files: monthly sentiment, dominance tables, correlations, forecast outputs, processing log |
| Root `*.py` | Review scrapers, sentiment scoring, aggregation, dominance, correlation, company analysis and forecasting scripts |
| `checks/` | Scripts used to check which games had reviews and that the final list of 50 lined up with the master list |
| Root `*.png` | Charts from the analysis (Top 10 dominance, Top 5 trends, correlation histogram, forecast charts) |
| `create_final_50_reviews.py`, `compare_reviews.py`, `process_reviews.py` | Combine the per-game files into the final 50-game review file and check them against the master list |
| `resident_evil_reviews_steam.py` | Steam scraper for Resident Evil 4 Remake |
| `create_games30_dataset.py` | Builds the 30-game metadata table (users, rating, revenue, IP strength) with a fixed random seed. See the limits below |
| `data/review_progress_summary.csv` | Collection progress per game |
| `selected 50 games.txt` | The 50 games used in the study |

## Large Steam review file

A large Steam reviews file is stored on Google Drive because it is too big for GitHub: [steam_reviews_date_processed.csv](https://drive.google.com/file/d/1LW8gO_eWrTvocssEsrJeCMldLS2TjpVu/view) (about 5.4 GB, 21,747,371 reviews, 315 games, columns: game name, review text, timestamp, month). Dates were converted with `process_steam_timestamps.py`. Games that are not on Steam (Valorant, Fortnite, World of Warcraft) are not in it. The study's per-game results use the per-game review files described above.

## Limits and honest notes

- **Game metadata is not collected data.** As the dissertation also states, user counts are estimated proxies (not official DAU/MAU), missing months are filled by linear interpolation, and IP strength is a manually defined score. Monthly active users, user rating, revenue and IP strength come from a prepared master table, not from the scrapers. For the games covered by `create_games30_dataset.py` (30 games, including Minecraft and 8 Ball Pool) these values are produced by that script with a fixed random seed, so they are modelled placeholders rather than measured figures. For the other games the table has user numbers for January of 2023, 2024 and 2025 only, and the months between were filled in. Because rating, users and IP strength make up three of the four parts of the dominance score, treat dominance, and forecasts of user numbers, as illustrative. The review sentiment is the real, collected part.
- **Short review history.** Because most scrapers stopped at the newest 10,000 reviews, many games cover only a few months of 2025. The median game has about 5 months of real sentiment data out of the 36 months from Jan 2023 to Dec 2025, and only about 10 games have 30 or more. Monthly sentiment and forecasts are therefore indicative for most games.
- **20 of 60 games** have one constant sentiment value across the 36 months, so they are left out of the correlations. Five games have unreadable review dates (the 1970-01 rows come from missing timestamps).
- **ARX was tested on Minecraft only.** It uses the real sentiment of each test month, which is more favourable than a true forecast, and it still did not beat Holt.
- **Holt's smoothing settings** were chosen by searching for the lowest RMSE on the test year itself, so its advantage is probably somewhat optimistic.
- Company-level correlations with dominance are close to 1 because sentiment is one of the four parts of the dominance score, so they are not independent evidence.
- **Games with no review data.** Valorant, Fortnite and World of Warcraft are not on Steam, and their Play Store files came back empty. Tekken 3, Up Beat and Zombie Fight share one identical file (Tekken 3 reviews), the Line Rider file contains Batman reviews, and Football Manager (15 rows) and Elden Ring (180 rows) have very little. Results for these games should not be relied on.
- **Forecasts.** Witcher 3, Elden Ring, Valorant and CoD Warzone have no monthly review counts in the final monthly table, so their AR(1) and Holt forecasts rest on the few real January user figures, not on review sentiment.
- The scripts use local Windows paths (`C:\Disertation\...`). Change these before running them.
- The raw per-game review files are not included because of their size and because they contain public reviewer names.

## Tools

Python (pandas, NumPy, SciPy, matplotlib, requests, google-play-scraper).
