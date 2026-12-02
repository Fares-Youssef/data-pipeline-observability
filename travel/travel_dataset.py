import json
from datetime import datetime, timezone
from pathlib import Path

from travel_features import fetch, ASWAN

START, END = "2015-01-01", "2024-12-31"
OUT = Path(__file__).parent / "data"


def build():
    OUT.mkdir(exist_ok=True)
    df = fetch(*ASWAN, START, END)
    df.to_csv(OUT / "aswan_era5_daily.csv", index=False)
    meta = {
        "source": "Open-Meteo Historical Weather API (ERA5 reanalysis)",
        "location": {"name": "Aswan", "lat": ASWAN[0], "lon": ASWAN[1]},
        "period": [START, END],
        "rows": int(len(df)),
        "missing_per_column": {c: int(n) for c, n in df.isna().sum().items()},
        "fetched_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "note": "Reanalysis grid data, not station measurements.",
    }
    (OUT / "aswan_era5_daily.meta.json").write_text(json.dumps(meta, indent=2))
    return df, meta


if __name__ == "__main__":
    df, meta = build()
    print("rows:", meta["rows"])
    print("missing:", meta["missing_per_column"])
    print("saved in:", OUT)