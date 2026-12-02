import pandas as pd
from travel_features import monthly
from travel_score import lin, score, WEIGHTS, CONFIG


def make_daily(years, precip):
    days = pd.date_range("2023-01-01", periods=365 * years)
    return pd.DataFrame({
        "time": days,
        "temperature_2m_max": 30.0,
        "temperature_2m_min": 15.0,
        "precipitation_sum": precip,
        "wind_speed_10m_max": 20.0,
    })


def test_lin_inside_good_range_is_100():
    assert lin(25, *CONFIG["tmax"]) == 100.0


def test_lin_at_and_beyond_bad_bound_is_0():
    assert lin(42, *CONFIG["tmax"]) == 0.0
    assert lin(60, *CONFIG["tmax"]) == 0.0
    assert lin(5, *CONFIG["tmax"]) == 0.0


def test_weights_sum_to_one():
    assert abs(sum(WEIGHTS.values()) - 1.0) < 1e-9


def test_score_mild_beats_hot():
    df = pd.DataFrame(
        {"tmax": [25, 42], "tmin": [12, 30], "rain_days_pct": [0, 0],
         "wind_max": [10, 40], "years": [10, 10]},
        index=[1, 2],
    )
    out = score(df)
    assert out.index[0] == 1
    assert out.loc[1, "score"] == 100.0
    assert out.loc[2, "score"] == 15.0


def test_rain_penalty_reaches_zero():
    df = pd.DataFrame(
        {"tmax": [25], "tmin": [12], "rain_days_pct": [20],
         "wind_max": [10], "years": [10]},
        index=[1],
    )
    assert score(df).loc[1, "s_rain"] == 0.0


def test_monthly_rain_days_pct():
    assert (monthly(make_daily(2, precip=5.0))["rain_days_pct"] == 100.0).all()
    assert (monthly(make_daily(2, precip=0.0))["rain_days_pct"] == 0.0).all()


def test_monthly_counts_years_for_missing_data_warning():
    assert (monthly(make_daily(1, precip=0.0))["years"] == 1).all()
    assert monthly(make_daily(2, precip=0.0))["years"].min() == 2