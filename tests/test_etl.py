import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

from etl_scripts.etl import (
    STANDARD_COLS,
    _gather_files,
    _load_code_descriptions,
    _normalize_common,
    process_mode,
)
from etl_scripts.validate import check_required_columns, incomplete_years


class NormalizeCommonTests(unittest.TestCase):
    def test_normalizes_source_columns_and_rejects_invalid_values(self) -> None:
        raw = pd.DataFrame(
            {
                "Report Date": ["2025-01-02", "2025-01-03", "2025-01-04"],
                "Time": [0.5, "930", "25:00"],
                "Day": [" Thursday ", "Friday", "Saturday"],
                "Location": [" Bloor Station ", "Union Station", "Bay Station"],
                "Route": [" 2 ", "1", "2"],
                "Direction": ["north", "W", "unknown"],
                "Delay Code": ["  muis  ", "SUDP", None],
                "Mins Delay": [5, -1, "12"],
                "Mins Gap": [10, 4, "invalid"],
                "Vehicle": ["5010", "not-a-number", 5210],
            }
        )

        actual = _normalize_common(raw, "subway", Path("data/raw/sample.csv"))

        self.assertEqual(list(actual.columns), STANDARD_COLS)
        self.assertEqual(actual["source"].tolist(), ["subway"] * 3)
        self.assertEqual(actual["time"].tolist()[:2], ["12:00", "09:30"])
        self.assertTrue(pd.isna(actual.loc[2, "time"]))
        self.assertEqual(actual["bound"].tolist()[:2], ["N", "W"])
        self.assertTrue(pd.isna(actual.loc[2, "bound"]))
        self.assertEqual(actual.loc[0, "station"], "Bloor Station")
        self.assertEqual(actual.loc[0, "code"], "MUIS")
        self.assertTrue(pd.isna(actual.loc[1, "min_delay"]))
        self.assertTrue(pd.isna(actual.loc[2, "min_gap"]))
        self.assertEqual(check_required_columns(actual), [])

    def test_gather_files_excludes_metadata_and_orders_inputs(self) -> None:
        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            for name in [
                "z_delays.xlsx",
                "a_delays.csv",
                "Code Descriptions.csv",
                "README.csv",
                "bus_sample_2024.csv",
                "ttc-subway-delay-codes.xlsx",
                "notes.txt",
            ]:
                (root / name).touch()

            self.assertEqual(
                [path.name for path in _gather_files(root)],
                ["a_delays.csv", "z_delays.xlsx"],
            )

    def test_reads_every_monthly_sheet_of_a_workbook(self) -> None:
        january = {
            "Report Date": ["2019-01-05"],
            "Route": ["70"],
            "Time": ["08:15"],
            "Location": ["Main Station"],
            "Incident": ["Mechanical"],
            "Min Delay": [10],
            "Min Gap": [20],
        }
        # April 2019 renamed the delay columns and added an incident number.
        april = {
            "Report Date": ["2019-04-06"],
            "Route": ["25"],
            "Time": ["17:40"],
            "Location": ["Don Mills"],
            "Incident ID": [3],
            "Incident": ["Diversion"],
            "Delay": [7],
            "Gap": [14],
        }
        with TemporaryDirectory(dir=Path.cwd()) as temp_dir:
            source_dir = Path(temp_dir) / "raw_bus"
            source_dir.mkdir()
            with pd.ExcelWriter(source_dir / "delays-2019.xlsx") as book:
                for name, sheet in [("Jan 2019", january), ("Apr 2019", april), ("Notes", {})]:
                    pd.DataFrame(sheet).to_excel(book, sheet_name=name, index=False)

            actual = process_mode(source_dir, "bus", None)

        self.assertEqual([str(day) for day in actual["date"]], ["2019-01-05", "2019-04-06"])
        self.assertEqual(actual["code"].tolist(), ["MECHANICAL", "DIVERSION"])
        self.assertEqual(actual["min_delay"].tolist(), [10, 7])
        self.assertEqual(actual["min_gap"].tolist(), [20, 14])

    def test_repairs_dashes_the_code_list_encoded_twice(self) -> None:
        dash = "\u2013"
        twice = dash.encode("utf-8").decode("latin-1")
        with TemporaryDirectory() as temp_dir:
            pd.DataFrame(
                {
                    "CODE": ["MUPAA", "SUDP"],
                    "DESCRIPTION": [f"PAA {twice} NO TROUBLE FOUND", "DISORDERLY PATRON"],
                }
            ).to_csv(Path(temp_dir) / "Code Descriptions.csv", index=False)

            codes = _load_code_descriptions(Path(temp_dir))

        self.assertEqual(
            codes["description"].tolist(),
            [f"PAA {dash} NO TROUBLE FOUND", "DISORDERLY PATRON"],
        )

    def test_validation_reports_years_without_all_months(self) -> None:
        full_year = pd.date_range("2022-01-01", periods=12, freq="MS")
        dates = ["2020-01-15", *full_year.strftime("%Y-%m-%d"), "2023-02-01"]
        frame = pd.DataFrame({"date": dates, "source": "bus"})

        self.assertEqual(
            incomplete_years(frame),
            ["bus 2020: 1 of 12 months", "bus 2021: 0 of 12 months"],
        )


if __name__ == "__main__":
    unittest.main()
