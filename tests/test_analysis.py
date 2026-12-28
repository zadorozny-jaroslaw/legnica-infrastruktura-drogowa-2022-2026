import csv
from collections import Counter
from decimal import Decimal as D
from pathlib import Path
import unittest

from analysis.model import (
    ROOT, DATA, budget, by_year, early_plan, matched_november,
    price_index, project_costs, read_csv, scenarios, statistics, task_counts,
)


class BudgetTests(unittest.TestCase):
    def test_exact_aggregates(self):
        # Kwoty kontrolne wynikające z raportu, w PLN (nie mln).
        expected = {
            1: ("2190551.65", "2120780.33", "75310971.40", "85248909.36"),
            2: ("3253355.00", "3010201.36", "102593493.62", "114971216.92"),
            3: ("5558748.15", "5476005.58", "57923623.29", "76734756.80"),
            4: ("12335393.95", "10248886.35", "63603578.79", "92392616.05"),
            5: ("12716393.95", "2846377.40", "50522637.53", "69488696.55"),
            7: ("33781160.09", "9641795.91", "42709515.22", "68198249.30"),
        }
        keys = ("repair_plan_pln", "repair_execution_pln", "investment_execution_pln",
                "all_road_chapters_execution_pln")
        for sid, v in expected.items():
            with self.subTest(source_id=sid):
                b = budget(sid)
                self.assertEqual(tuple(b[key] for key in keys), tuple(map(D, v)))
                self.assertEqual(b["other_execution_pln"] + b["repair_and_investment_pln"],
                                 b["all_road_chapters_execution_pln"])
                self.assertGreaterEqual(b["other_execution_pln"], D("0"))

    def test_early_plans(self):
        vals = ("1650000", "1281566", "3840000", "11095180.50", "21548474")
        for year, value in zip(range(2022, 2027), vals):
            self.assertEqual(early_plan(year)["early_plan_pln"], D(value))
        self.assertEqual(early_plan(2023)["early_plan_date"], "2023-03-31")
        self.assertEqual(early_plan(2024)["early_plan_date"], "2024-01-31")

    def test_nonexp_and_matched_periods(self):
        self.assertEqual(budget(3)["investment_nonexp_pln"], D("23191519.76"))
        self.assertEqual(budget(4)["repair_nonexp_pln"], D("3934402.02"))
        n25, n26 = matched_november()
        self.assertEqual(n25["period_end"], "2025-11-30")
        self.assertEqual(n26["period_end"], "2026-11-30")
        for row in (n25, n26):
            self.assertIsNone(row["repair_nonexp_pln"])
            self.assertIsNone(row["investment_nonexp_pln"])

    def test_inflation_and_intensity(self):
        self.assertEqual(price_index()[2025], D("1.22336124"))
        rows = {r["year"]: r for r in by_year()}
        self.assertIsNone(rows[2026]["repair_2022_prices_pln"])
        self.assertIsNone(rows[2026]["public_repair_per_existing_km_pln"])
        self.assertEqual(rows[2025]["public_repair_execution_pln"], D("9945473.85"))
        self.assertEqual(rows[2025]["repair_per_registered_resident_pln"].quantize(D("0.1")), D("116.7"))

    def test_report_statistics(self):
        stats = statistics()
        expected = {
            "repair_nominal_change_2023_2025_pct": "240.5",
            "investment_change_2023_2025_pct": "-38.0",
            "all_chapters_change_2023_2025_pct": "-19.6",
            "repair_and_investment_real_change_2023_2025_pct": "-36.4",
            "repair_change_nov_2025_2026_pct": "238.7",
        }
        for key, value in expected.items():
            self.assertEqual(stats[key].quantize(D("0.1")), D(value))
        self.assertEqual(stats["repair_real_ratio_2023_2025"].quantize(D("0.01")), D("3.09"))
        self.assertEqual(stats["repair_2025_dec_difference_pln"], D("7402508.95"))


class PhysicalTests(unittest.TestCase):
    def test_road_history(self):
        stats = statistics()
        self.assertEqual(stats["historical_length_2017_2023_km"], D("18.3"))
        self.assertEqual(stats["historical_median_km"], D("1.3"))
        self.assertEqual(stats["historical_min_km"], D("0.4"))
        self.assertEqual(stats["historical_max_km"], D("7.6"))

    def test_projects_and_status(self):
        stats = statistics()
        self.assertEqual(stats["four_projects_cost_pln"], D("23659223.72"))
        self.assertEqual(stats["four_projects_funding_pln"], D("12174851.26"))
        self.assertEqual(stats["four_projects_funding_pct"].quantize(D("0.1")), D("51.5"))
        self.assertEqual({r["classification"]: r["count"] for r in task_counts()}, {
            "dokumentacja_projektowa": 2, "wykonane_lub_zakonczone": 14,
            "wykonany_etap_I": 1, "zakonczenie_plan_2026": 6})
        self.assertEqual(len(project_costs()), 6)

    def test_scenarios_not_measurements(self):
        value = next(r for r in scenarios() if r["volume_ratio_2025_to_2023"] == D("3"))
        self.assertEqual(value["hypothetical_real_unit_cost_change_pct"].quantize(D("0.1")), D("3.2"))


class InputTests(unittest.TestCase):
    def test_source_links_and_ids(self):
        sources = read_csv("zrodla.csv")
        self.assertEqual(len(sources), 25)
        ids = {int(row["source_id"]) for row in sources}
        self.assertEqual(ids, set(range(1, 26)))
        self.assertTrue(all(row["url"].startswith("https://") for row in sources))
        for path in DATA.glob("*.csv"):
            for row in read_csv(path.name):
                values = row.get("source_ids") or row.get("source_id") or ""
                for sid in values.split(";"):
                    self.assertIn(int(sid), ids, path.name)

    def test_unique_financial_keys(self):
        rows = read_csv("rb28s_wiersze.csv")
        self.assertEqual(len(rows), 65)
        keys = [(r["source_id"], r["chapter"], r["paragraph"]) for r in rows]
        self.assertEqual(len(keys), len(set(keys)))
        self.assertTrue(all(r["page"] in {"2", "3"} for r in rows))

    def test_published_results_match_model(self):
        for file, rows in (("finanse.csv", by_year()),
                           ("porownanie_I_XI.csv", matched_november()),
                           ("koszty_projektow.csv", project_costs()),
                           ("statusy_zadan_2025.csv", task_counts()),
                           ("scenariusze.csv", scenarios())):
            with (ROOT / "wyniki" / file).open(encoding="utf-8", newline="") as f:
                published = list(csv.DictReader(f))
            expected = [{k: "" if v is None else str(v) for k, v in row.items()} for row in rows]
            self.assertEqual(published, expected, file)

    def test_artifacts_present(self):
        self.assertTrue((ROOT / "raport.pdf").read_bytes().startswith(b"%PDF-"))
        self.assertEqual(len(list((ROOT / "wykresy").glob("*.png"))), 10)


if __name__ == "__main__":
    unittest.main()
