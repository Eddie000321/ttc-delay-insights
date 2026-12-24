"""Print the numbers quoted in docs/findings.md from the cleaned CSV.

Run after the ETL: python analysis/findings.py
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

CSV = Path("data/processed/ttc_delays.csv")
MODES = ["bus", "streetcar", "subway"]
# Years for which every mode has a complete file.
SHARED_YEARS = [2018, 2019, 2020, 2022, 2023, 2024]


def load(csv_path: Path = CSV) -> pd.DataFrame:
    text = {c: "string" for c in ["time", "station", "code", "description"]}
    df = pd.read_csv(csv_path, usecols=["date", "min_delay", "min_gap", "source", *text], dtype=text)
    df["date"] = pd.to_datetime(df["date"])
    df["hour"] = pd.to_numeric(df["time"].str[:2])
    return df


def main() -> None:
    df = load()
    delay = df.groupby("source")["min_delay"]
    shared = df[df["date"].dt.year.isin(SHARED_YEARS)]
    summary = pd.DataFrame(
        {
            "records": df.groupby("source").size(),
            "first": df.groupby("source")["date"].min().dt.date,
            "last": df.groupby("source")["date"].max().dt.date,
            "per shared year": (shared.groupby("source").size() / len(SHARED_YEARS)).round(),
            "median delay": delay.median(),
            "mean delay": delay.mean().round(1),
            "zero-minute share": delay.apply(lambda s: (s == 0).mean()).round(2),
            "median gap": df.groupby("source")["min_gap"].median(),
            "delays over 12 h": delay.apply(lambda s: int((s > 720).sum())),
        }
    )
    print(summary.T.to_string())

    print("\nEvents per hour compared with the average hour")
    hours = df.groupby(["source", "hour"]).size().unstack(0)
    ratio = hours / hours.mean()
    for label, start, end in [("7-9 AM", 7, 9), ("4-6 PM", 16, 18)]:
        print(label, ratio.loc[start:end].mean().round(2).to_dict())
    print("busiest hour", {mode: int(ratio[mode].idxmax()) for mode in MODES})

    print("\nMost frequent causes, share of the mode's records")
    for mode in MODES:
        rows = df[df["source"] == mode]
        label = rows["description"].fillna(rows["code"])
        print(mode, (label.value_counts() / len(rows)).head(5).round(3).to_dict())

    subway = df[df["source"] == "subway"]
    wording = subway["description"].fillna("")
    signal = wording.str.contains("SIGNAL")
    weather = wording.str.contains(r"WEATHER|SNOW|STORM")
    print("\nSubway: signal share", round(signal.mean(), 3), "| MUSAN share", round((subway["code"] == "MUSAN").mean(), 3))
    print("Subway weather records by month", subway[weather].groupby(subway["date"].dt.month).size().to_dict())
    print("Subway stations with the most records", subway["station"].value_counts().head(5).to_dict())


if __name__ == "__main__":
    main()
