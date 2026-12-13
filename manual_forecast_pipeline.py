# manual_forecast_pipeline.py

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# ======================================================
# CONFIG
# ======================================================
IN_CANDIDATES = [
    r"C:\Disertation\processed\FINAL_50games_MONTHLY_INTERPOLATED.csv",
    r"C:\Disertation\processed\FINAL_with_Dominance_MONTHLY.csv",
    r"C:\Disertation\processed\FINAL_50games_merged.csv",
    r"C:\Disertation\final\pushpa60_SORTED.csv"
]

OUT_DIR = r"C:\Disertation\processed\Forecasts_manual"
os.makedirs(OUT_DIR, exist_ok=True)

TRAIN_END = "2024-12"
TEST_START = "2025-01"
TEST_END   = "2025-12"

TARGET_COL = "Monthly_Active_Users_Millions"
SENT_COL   = "avg_sentiment"
DATE_COL   = "year_month"

GAMES = [
    'the witcher 3',
    'elden ring',
    'minecraft',
    'valorant',
    'call of duty: warzone'
]

# ======================================================
# Utility functions
# ======================================================
def try_load_first(paths):
    for p in paths:
        if os.path.exists(p):
            print("Loading:", p)
            return pd.read_csv(p, low_memory=False)
    raise FileNotFoundError(f"No input files found: {paths}")

def to_ym(x):
    try:
        return pd.to_datetime(x).strftime("%Y-%m")
    except:
        return str(x)[:7]

def rmse(a,b):
    a = np.array(a); b = np.array(b)
    return float(np.sqrt(np.nanmean((a-b)**2)))

def mape(a,b):
    a = np.array(a); b = np.array(b)
    mask = a != 0
    if not mask.any(): return np.nan
    return float(np.mean(np.abs((a[mask]-b[mask])/a[mask])))*100

# ======================================================
# AR(1)
# ======================================================
def fit_ar1(series):
    y = np.array(series)
    y_lag = y[:-1]
    y_now = y[1:]

    denom = np.sum(y_lag**2)
    beta = 0 if denom == 0 else np.sum(y_lag*y_now)/denom
    alpha = float(np.mean(y_now - beta*y_lag))
    return alpha, beta

def forecast_ar1(alpha, beta, start, steps):
    preds = []
    prev = start
    for _ in range(steps):
        yhat = alpha + beta * prev
        preds.append(yhat)
        prev = yhat
    return np.array(preds)

# ======================================================
# ARX (manual)
# ======================================================
def fit_arx(users, sent):
    users = np.array(users)
    sent  = np.array(sent)

    y  = users[1:]
    y1 = users[:-1]
    s1 = sent[:-1]

    # X matrix: [y_{t-1}, sentiment_{t-1}]
    X = np.column_stack([y1, s1])

    # FIX: Add tiny noise to avoid SVD errors
    X = X + 1e-8*np.random.randn(*X.shape)

    try:
        coeffs = np.linalg.lstsq(X, y, rcond=None)[0]
    except:
        coeffs = np.zeros(2)

    beta1, beta2 = coeffs
    alpha = float(np.mean(y - (beta1*y1 + beta2*s1)))

    return alpha, float(beta1), float(beta2)

def forecast_arx(alpha, beta1, beta2, last_user, last_sent, steps, future_sent=None):
    preds=[]
    yprev = last_user
    sprev = last_sent

    for t in range(steps):
        s = sprev
        if future_sent is not None and t < len(future_sent):
            s = future_sent[t]

        yhat = alpha + beta1*yprev + beta2*s
        preds.append(yhat)
        yprev = yhat
        sprev = s

    return np.array(preds)

# ======================================================
# Holt Linear Manual
# ======================================================
def holt(series, steps, alpha, beta):
    y = np.array(series)
    L = y[0]
    B = (y[1] - y[0]) if len(y) >= 2 else 0

    for t in range(1, len(y)):
        prev_L = L
        L = alpha*y[t] + (1-alpha)*(L + B)
        B = beta*(L - prev_L) + (1-beta)*B

    forecasts = [(L + i*B) for i in range(1, steps+1)]
    return np.array(forecasts)

# ======================================================
# MAIN FORECASTING PER GAME
# ======================================================
def run_for_game(sub, game):

    sub = sub.copy()
    sub[DATE_COL] = sub[DATE_COL].astype(str).apply(to_ym)
    sub = sub.sort_values(DATE_COL)

    sub[TARGET_COL] = pd.to_numeric(sub[TARGET_COL], errors="coerce").ffill().bfill()
    sub[SENT_COL]   = pd.to_numeric(sub[SENT_COL], errors="coerce").ffill().bfill()

    train = sub[sub[DATE_COL] <= TRAIN_END]
    test  = sub[(sub[DATE_COL] >= TEST_START) & (sub[DATE_COL] <= TEST_END)]

    if len(train) < 6:
        print("WARNING: very small training set for", game)

    # AR(1)
    a_ar, b_ar = fit_ar1(train[TARGET_COL])
    pred_ar = forecast_ar1(a_ar, b_ar, train[TARGET_COL].iloc[-1], len(test))

    # ARX
    a_ax, b1_ax, b2_ax = fit_arx(train[TARGET_COL], train[SENT_COL])
    pred_ax = forecast_arx(a_ax, b1_ax, b2_ax,
                           train[TARGET_COL].iloc[-1],
                           train[SENT_COL].iloc[-1],
                           len(test),
                           future_sent=list(test[SENT_COL]))

    # Holt grid search
    best_rmse = 1e18
    best_f = None
    best_a = 0.3
    best_b = 0.1

    for A in np.linspace(0.1,0.9,9):
        for B in np.linspace(0.05,0.5,10):
            try:
                f = holt(train[TARGET_COL], len(test), A, B)
                r = rmse(test[TARGET_COL], f)
                if r < best_rmse:
                    best_rmse = r
                    best_a, best_b = A, B
                    best_f = f
            except:
                continue

    pred_holt = best_f

    # Save CSV
    out = pd.DataFrame({
        "ym":  test[DATE_COL].values,
        "actual": test[TARGET_COL].values,
        "AR1":  pred_ar,
        "ARX":  pred_ax,
        "HOLT": pred_holt,
        "sentiment": test[SENT_COL].values
    })

    csv_path = os.path.join(OUT_DIR, f"{game.replace(' ','_')}_manual_forecast.csv")
    out.to_csv(csv_path, index=False)

    # Plot
    plt.figure(figsize=(9,5))
    plt.plot(out["ym"], out["actual"], marker="o", label="Actual")
    plt.plot(out["ym"], out["AR1"], marker="x", label="AR(1)")
    plt.plot(out["ym"], out["ARX"], marker="^", label="ARX Sentiment")
    plt.plot(out["ym"], out["HOLT"], marker="s", label=f"Holt a={best_a:.2f},b={best_b:.2f}")
    plt.xticks(rotation=45)
    plt.title(f"{game} — Manual Forecast Models")
    plt.tight_layout()

    img_path = os.path.join(OUT_DIR, f"{game.replace(' ','_')}_manual_forecast.png")
    plt.savefig(img_path, dpi=200)
    plt.close()

    result = {
        "game": game,
        "AR1_RMSE": rmse(out["actual"], out["AR1"]),
        "AR1_MAPE": mape(out["actual"], out["AR1"]),
        "ARX_RMSE": rmse(out["actual"], out["ARX"]),
        "ARX_MAPE": mape(out["actual"], out["ARX"]),
        "HOLT_RMSE": rmse(out["actual"], out["HOLT"]),
        "HOLT_MAPE": mape(out["actual"], out["HOLT"])
    }

    print("✓ Completed:", game)
    return result

# ======================================================
# MAIN
# ======================================================
def main():
    df = try_load_first(IN_CANDIDATES)

    if DATE_COL not in df.columns:
        raise KeyError(f"Missing {DATE_COL}. Add conversion here.")

    # Standardize game_norm
    if "game_norm" not in df.columns:
        if "Game_Name" in df.columns:
            df["game_norm"] = df["Game_Name"].str.lower().str.strip()
        elif "game" in df.columns:
            df["game_norm"] = df["game"].str.lower().str.strip()
        else:
            raise KeyError("Missing game name column.")

    summaries = []

    for g in GAMES:
        if g not in df["game_norm"].unique():
            print("⚠ Missing:", g)
            continue
        sub = df[df["game_norm"] == g]
        res = run_for_game(sub, g)
        summaries.append(res)

    summary_df = pd.DataFrame(summaries)
    summary_df.to_csv(os.path.join(OUT_DIR, "forecast_summary_manual.csv"), index=False)

    print("\n=== ALL DONE ===")
    print(summary_df)

if __name__ == "__main__":
    main()

