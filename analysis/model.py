"""Agregacja danych wejściowych. Kwoty w PLN liczone w Decimal."""
from collections import Counter
import csv
from decimal import Decimal
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
CAPITAL = {"6050", "6057", "6059", "6370"}
ROAD_CHAPTERS = {"60015", "60016", "60017"}
REPORT_SOURCE_IDS = (1, 2, 3, 4, 7)
YEARS = (2022, 2023, 2024, 2025, 2026)
D = Decimal


def read_csv(name):
    with (DATA / name).open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def amount(rows, column):
    # Pusta komórka nie jest zerem. Nie obliczamy sumy niepełnej kolumny.
    rows = list(rows)
    if any(row[column] == "" for row in rows):
        return None
    return sum((D(row[column]) for row in rows), D(0))


def budget(source_id):
    """Sumy kol. 5, 7, 12 dla wybranego sprawozdania, bez podwójnego liczenia."""
    rows = [r for r in read_csv("rb28s_wiersze.csv")
            if int(r["source_id"]) == source_id]
    if not rows:
        raise ValueError(f"Brak sprawozdania {source_id}")
    totals = [r for r in rows if r["record_type"] == "chapter_total"]
    if {r["chapter"] for r in totals} != ROAD_CHAPTERS or len(totals) != 3:
        raise ValueError("Oczekiwano dokładnie trzech sum rozdziałów")
    repairs = [r for r in rows if r["paragraph"] == "4270"]
    investment = [r for r in rows if r["paragraph"] in CAPITAL]
    public_repairs = [r for r in repairs if r["chapter"] != "60017"]
    result = {
        "source_id": source_id,
        "year": int(rows[0]["year"]),
        "period_end": rows[0]["period_end"],
        "repair_plan_pln": amount(repairs, "plan_pln"),
        "repair_execution_pln": amount(repairs, "execution_pln"),
        "public_repair_execution_pln": amount(public_repairs, "execution_pln"),
        "investment_execution_pln": amount(investment, "execution_pln"),
        "all_road_chapters_execution_pln": amount(totals, "execution_pln"),
        "repair_nonexp_pln": amount(repairs, "nonexp_pln"),
        "investment_nonexp_pln": amount(investment, "nonexp_pln"),
    }
    result["repair_and_investment_pln"] = (
        result["repair_execution_pln"] + result["investment_execution_pln"]
    )
    result["other_execution_pln"] = (
        result["all_road_chapters_execution_pln"] - result["repair_and_investment_pln"]
    )
    result["repair_execution_pct"] = (
        result["repair_execution_pln"] / result["repair_plan_pln"] * 100
    )
    return result


def early_plan(year):
    rows = [r for r in read_csv("plany_wczesne.csv") if int(r["year"]) == year]
    if not rows:
        raise ValueError(f"Brak planu wczesnego za {year}")
    return {
        "early_plan_pln": amount(rows, "plan_pln"),
        "early_plan_date": rows[0]["period_end"],
        "early_plan_source_id": int(rows[0]["source_id"]),
    }


def price_index():
    """Indeks łańcuchowy, 2022 = 1. Nie imputujemy roku 2026."""
    result = {}
    factor = D(1)
    for row in read_csv("ceny_gus.csv"):
        year = int(row["year"])
        if row["price_change_pct"] != "":
            factor *= 1 + D(row["price_change_pct"]) / 100
        result[year] = factor
    return result


def change(old, new):
    return (new / old - 1) * 100


def by_year():
    """Dane roczne 2022–2025 oraz stan I–XI 2026, jawna data okresu."""
    indices = price_index()
    infrastructure = {int(r["year"]): r for r in read_csv("infrastruktura.csv")}
    output = []
    for sid in REPORT_SOURCE_IDS:
        b = budget(sid)
        year = b["year"]
        b.update(early_plan(year))
        b["plan_change_pct"] = change(b["early_plan_pln"], b["repair_plan_pln"])
        b["price_index_2022"] = indices.get(year)
        b["repair_2022_prices_pln"] = None
        b["repair_investment_2022_prices_pln"] = None
        b["repair_nonexp_pct"] = None
        b["investment_nonexp_pct"] = None
        b["public_repair_per_existing_km_pln"] = None
        b["repair_per_registered_resident_pln"] = None
        if year in indices:
            b["repair_2022_prices_pln"] = b["repair_execution_pln"] / indices[year]
            b["repair_investment_2022_prices_pln"] = b["repair_and_investment_pln"] / indices[year]
        if b["repair_nonexp_pln"] is not None:
            b["repair_nonexp_pct"] = b["repair_nonexp_pln"] / b["repair_execution_pln"] * 100
            b["investment_nonexp_pct"] = b["investment_nonexp_pln"] / b["investment_execution_pln"] * 100
        if year in infrastructure:
            i = infrastructure[year]
            b["public_repair_per_existing_km_pln"] = b["public_repair_execution_pln"] / D(i["public_roads_km"])
            b["repair_per_registered_resident_pln"] = b["repair_execution_pln"] / D(i["registered_residents"])
        output.append(b)
    return output


def matched_november():
    return [budget(5), budget(7)]


def project_costs():
    results = []
    for row in read_csv("projekty.csv"):
        cost = D(row["cost_pln"])
        funding = D(row["funding_pln"]) if row["funding_pln"] else None
        results.append({
            **row,
            "funding_share_pct": funding / cost * 100 if funding is not None else None,
            "whole_cost_per_km_pln": cost * 1000 / D(row["length_m"]) if row["length_m"] else None,
            "whole_cost_per_asphalt_m2_pln": cost / D(row["asphalt_area_m2"]) if row["asphalt_area_m2"] else None,
        })
    return results


def task_counts():
    counts = Counter(r["classification"] for r in read_csv("zadania_2025.csv"))
    return [{"classification": k, "count": v, "pct": D(v) * 100 / sum(counts.values())}
            for k, v in sorted(counts.items())]


def scenarios():
    annual = {r["year"]: r for r in by_year()}
    ratio = annual[2025]["repair_2022_prices_pln"] / annual[2023]["repair_2022_prices_pln"]
    return [{"volume_ratio_2025_to_2023": v,
             "hypothetical_real_unit_cost_change_pct": (ratio / v - 1) * 100}
            for v in map(D, ("1.5", "2", "3", "4", "5"))]


def statistics():
    annual = {r["year"]: r for r in by_year()}
    a, b = annual[2023], annual[2025]
    n25, n26 = matched_november()
    hist = [D(r["construction_km"]) + D(r["reconstruction_km"])
            for r in read_csv("budowa_przebudowa.csv")]
    p = [r for r in project_costs() if r["reference_year"] == "2025"]
    cost_sum = sum(D(r["cost_pln"]) for r in p)
    funding_sum = sum(D(r["funding_pln"]) for r in p)
    return {
        "repair_nominal_change_2023_2025_pct": change(a["repair_execution_pln"], b["repair_execution_pln"]),
        "repair_real_ratio_2023_2025": b["repair_2022_prices_pln"] / a["repair_2022_prices_pln"],
        "investment_change_2023_2025_pct": change(a["investment_execution_pln"], b["investment_execution_pln"]),
        "all_chapters_change_2023_2025_pct": change(a["all_road_chapters_execution_pln"], b["all_road_chapters_execution_pln"]),
        "repair_and_investment_real_change_2023_2025_pct": change(a["repair_investment_2022_prices_pln"], b["repair_investment_2022_prices_pln"]),
        "repair_change_nov_2025_2026_pct": change(n25["repair_execution_pln"], n26["repair_execution_pln"]),
        "repair_2025_dec_difference_pln": b["repair_execution_pln"] - n25["repair_execution_pln"],
        "repair_2025_dec_difference_pct_annual": (b["repair_execution_pln"] - n25["repair_execution_pln"]) / b["repair_execution_pln"] * 100,
        "historical_length_2017_2023_km": sum(hist),
        "historical_mean_km": sum(hist) / len(hist),
        "historical_median_km": median(hist),
        "historical_min_km": min(hist),
        "historical_max_km": max(hist),
        "four_projects_cost_pln": cost_sum,
        "four_projects_funding_pln": funding_sum,
        "four_projects_funding_pct": funding_sum / cost_sum * 100,
    }
