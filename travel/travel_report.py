from datetime import date

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

from travel_features import fetch, monthly, ASWAN
from travel_score import score
from travel_recommend import MONTHS, LIMITATIONS, LABELS, EXPECTED_YEARS


def build_report(df, path):
    ranked = score(df)
    by_month = ranked.sort_index()

    fig = plt.figure(figsize=(8.27, 11.69))  # A4
    fig.text(0.08, 0.95, "Aswan - Best Months to Visit", fontsize=18, weight="bold")
    fig.text(0.08, 0.925,
             f"Generated: {date.today()}  |  Data: ERA5 reanalysis, 2015-2024",
             fontsize=9)

    y = 0.88
    fig.text(0.08, y, "Top 3 months", fontsize=13, weight="bold")
    for month, row in ranked.head(3).iterrows():
        y -= 0.03
        weakest = min(LABELS, key=lambda k: row[k])
        line = (f"{MONTHS[month - 1]}: score {row['score']}  "
                f"(max {row['tmax']}°C / min {row['tmin']}°C, "
                f"weakest: {LABELS[weakest]})")
        fig.text(0.08, y, line, fontsize=10)

    short = by_month[by_month["years"] < EXPECTED_YEARS]
    if len(short):
        y -= 0.03
        fig.text(0.08, y, f"WARNING: {len(short)} month(s) have fewer than "
                          f"{EXPECTED_YEARS} years of data", fontsize=10, color="red")

    ax = fig.add_axes([0.1, 0.42, 0.8, 0.28])
    ax.bar([MONTHS[m - 1] for m in by_month.index], by_month["score"])
    ax.set_ylim(0, 100)
    ax.set_ylabel("Comfort score (0-100)")
    ax.set_title("Monthly comfort score")

    fig.text(0.08, 0.34, "Limitations", fontsize=13, weight="bold")
    y = 0.34
    for item in LIMITATIONS:
        y -= 0.03
        fig.text(0.08, y, "- " + item, fontsize=9)

    with PdfPages(path) as pdf:
        pdf.savefig(fig)
    plt.close(fig)


if __name__ == "__main__":
    df = monthly(fetch(*ASWAN, "2015-01-01", "2024-12-31"))
    out = f"aswan_travel_report_{date.today()}.pdf"
    build_report(df, out)
    print("Saved:", out)