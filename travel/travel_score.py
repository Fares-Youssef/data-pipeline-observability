from travel_features import fetch, monthly, ASWAN

# (good_lo, good_hi, bad_lo, bad_hi): جوه good = 100، وبيقل خطياً لحد 0 عند bad
CONFIG = {
    "tmax": (22, 29, 15, 42),
    "tmin": (10, 20, 3, 30),
    "wind": (0, 15, 15, 40),
}
WEIGHTS = {"tmax": 0.50, "tmin": 0.15, "rain": 0.15, "wind": 0.20}

def lin(x, good_lo, good_hi, bad_lo, bad_hi):
    if good_lo <= x <= good_hi:
        return 100.0
    if x < good_lo:
        return max(0.0, 100 * (x - bad_lo) / (good_lo - bad_lo))
    return max(0.0, 100 * (bad_hi - x) / (bad_hi - good_hi))

def score(df):
    out = df.copy()
    out["s_tmax"] = out["tmax"].apply(lambda x: lin(x, *CONFIG["tmax"]))
    out["s_tmin"] = out["tmin"].apply(lambda x: lin(x, *CONFIG["tmin"]))
    out["s_rain"] = out["rain_days_pct"].apply(lambda x: max(0.0, 100 - x * 5))
    out["s_wind"] = out["wind_max"].apply(lambda x: lin(x, *CONFIG["wind"]))
    out["score"] = (
        WEIGHTS["tmax"] * out["s_tmax"] + WEIGHTS["tmin"] * out["s_tmin"]
        + WEIGHTS["rain"] * out["s_rain"] + WEIGHTS["wind"] * out["s_wind"]
    ).round(1)
    return out.sort_values("score", ascending=False)

if __name__ == "__main__":
    df = monthly(fetch(*ASWAN, "2015-01-01", "2024-12-31"))
    print(score(df)[["tmax", "tmin", "wind_max", "score"]])