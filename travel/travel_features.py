import requests
import pandas as pd

URL = "https://archive-api.open-meteo.com/v1/archive"
ASWAN = (24.0889, 32.8998)

def fetch(lat, lon, start, end):
    r = requests.get(URL, params={
        "latitude": lat, "longitude": lon,
        "start_date": start, "end_date": end,
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,wind_speed_10m_max",
        "timezone": "Africa/Cairo",
    }, timeout=60)
    r.raise_for_status()
    df = pd.DataFrame(r.json()["daily"])
    df["time"] = pd.to_datetime(df["time"])
    return df

def monthly(df):
    df = df.assign(month=df["time"].dt.month, year=df["time"].dt.year)
    return df.groupby("month").agg(
        tmax=("temperature_2m_max", "mean"),
        tmin=("temperature_2m_min", "mean"),
        rain_days_pct=("precipitation_sum", lambda s: (s.dropna() >= 1).mean() * 100),
        wind_max=("wind_speed_10m_max", "mean"),
        years=("year", "nunique"),
    ).round(1)

if __name__ == "__main__":
    df = fetch(*ASWAN, "2015-01-01", "2024-12-31")
    print(monthly(df))