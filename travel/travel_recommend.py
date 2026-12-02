from travel_features import fetch, monthly, ASWAN
from travel_score import score

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
EXPECTED_YEARS = 10
LABELS = {"s_tmax": "daytime heat", "s_tmin": "night temperature",
          "s_rain": "rain", "s_wind": "wind"}
LIMITATIONS = [
    "Based on ERA5 reanalysis (grid data), not station measurements.",
    "Comfort score uses temperature and wind only (no humidity / heat index).",
    "Thresholds and weights are configurable assumptions, not scientific standards.",
    "Rain barely varies in Aswan, so it does not separate months.",
]

def recommend(df, top=3):
    ranked = score(df)
    for month, row in ranked.head(top).iterrows():
        weakest = min(LABELS, key=lambda k: row[k])
        print(f"{MONTHS[month - 1]}: score {row['score']} "
              f"(max {row['tmax']}C / min {row['tmin']}C)")
        print(f"  weakest factor: {LABELS[weakest]} ({row[weakest]:.0f}/100)")
        if row["years"] < EXPECTED_YEARS:
            print(f"  WARNING: only {int(row['years'])} years of data")
    print("\nLimitations:")
    for item in LIMITATIONS:
        print(" -", item)

if __name__ == "__main__":
    df = monthly(fetch(*ASWAN, "2015-01-01", "2024-12-31"))
    recommend(df)