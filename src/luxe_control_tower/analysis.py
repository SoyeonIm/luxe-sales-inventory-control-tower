"""Recalculate commercial KPIs and control checks from repository CSV files."""

from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path
from typing import Any, Iterable


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def number(row: dict[str, str], key: str) -> float:
    value = row.get(key, "")
    return float(value) if value not in ("", None) else 0.0


def safe_ratio(numerator: float, denominator: float) -> float:
    return numerator / denominator if denominator else 0.0


def sum_field(rows: Iterable[dict[str, str]], key: str) -> float:
    return sum(number(row, key) for row in rows)


def load_data(data_dir: Path) -> dict[str, list[dict[str, str]]]:
    return {
        "sales": read_csv(data_dir / "sales_data.csv"),
        "sku": read_csv(data_dir / "sku_master.csv"),
        "inventory": read_csv(data_dir / "inventory_snapshot.csv"),
        "orders": read_csv(data_dir / "order_control.csv"),
        "promotions": read_csv(data_dir / "promotion_spend.csv"),
    }


def calculate_metrics(data: dict[str, list[dict[str, str]]]) -> dict[str, Any]:
    sales = data["sales"]
    orders = data["orders"]
    inventory = data["inventory"]
    promotions = data["promotions"]

    actual_rows = [row for row in sales if row["status"] == "Actual"]
    forecast_rows = [row for row in sales if row["status"] == "Forecast"]
    backtest = [row for row in actual_rows if 4 <= int(row["month_number"]) <= 7]

    fy_outlook = sum_field(actual_rows, "actual_revenue") + sum_field(forecast_rows, "forecast_revenue")
    fy_budget = sum_field(sales, "budget_revenue")
    backtest_actual = sum_field(backtest, "actual_units")
    latest_wape = safe_ratio(sum_field(backtest, "absolute_error_units"), backtest_actual)
    naive_wape = safe_ratio(sum_field(backtest, "naive_absolute_error_units"), backtest_actual)
    latest_bias = safe_ratio(
        sum(number(row, "latest_forecast_units") - number(row, "actual_units") for row in backtest),
        backtest_actual,
    )

    requested = sum_field(orders, "requested_qty")
    allocated = sum_field(orders, "allocated_qty")
    promotion_forecast = sum_field(promotions, "forecast_final")
    promotion_gp = sum_field(promotions, "incremental_gp")
    ytd_actual = sum_field(actual_rows, "actual_revenue")
    future_revenue = sum_field(forecast_rows, "forecast_revenue")

    return {
        "fy_outlook": fy_outlook,
        "fy_budget": fy_budget,
        "variance_to_budget": safe_ratio(fy_outlook, fy_budget) - 1,
        "latest_wape": latest_wape,
        "latest_bias": latest_bias,
        "naive_wape": naive_wape,
        "forecast_value_add": naive_wape - latest_wape,
        "service_fill_rate": safe_ratio(allocated, requested),
        "revenue_at_risk": sum_field(orders, "revenue_at_risk"),
        "constrained_skus": sum(row["risk"] in {"STOCKOUT", "AT RISK"} for row in inventory),
        "pricing_exceptions": sum(row["pricing_issue"] == "CHECK" for row in orders),
        "overdue_orders": sum(row["delivery_risk"] == "OVERDUE" for row in orders),
        "promotion_budget": sum_field(promotions, "budget"),
        "promotion_forecast": promotion_forecast,
        "promotion_roi": safe_ratio(promotion_gp - promotion_forecast, promotion_forecast),
        "promotion_exceptions": sum(row["status"] != "ON TRACK" for row in promotions),
        "scenarios": {
            "downside": ytd_actual + future_revenue * 0.92 * 0.92,
            "base": fy_outlook,
            "upside": ytd_actual + future_revenue * 1.06 * 0.98,
        },
    }


def run_checks(data: dict[str, list[dict[str, str]]], metrics: dict[str, Any]) -> list[dict[str, Any]]:
    sales = data["sales"]
    sku = data["sku"]
    inventory = data["inventory"]
    orders = data["orders"]
    promotions = data["promotions"]

    allocated_by_sku: dict[str, float] = defaultdict(float)
    for row in orders:
        allocated_by_sku[row["sku"]] += number(row, "allocated_qty")
    allocatable_by_sku = {row["sku"]: number(row, "allocatable_qty") for row in inventory}
    master_skus = {row["sku"] for row in sku}

    checks = [
        ("sales_row_count", len(sales) == 576, len(sales), 576),
        ("sku_count", len(sku) == 12, len(sku), 12),
        ("stockist_count", len({row["stockist"] for row in sales}) == 4, len({row["stockist"] for row in sales}), 4),
        ("allocation_not_above_request", all(number(row, "allocated_qty") <= number(row, "requested_qty") + 1e-9 for row in orders), None, None),
        ("allocation_not_above_available", all(allocated_by_sku[key] <= allocatable_by_sku[key] + 1e-9 for key in allocated_by_sku), None, None),
        ("sku_mapping_complete", all(row["sku"] in master_skus for row in sales + orders + inventory), None, None),
        ("promotion_forecast_control", all(abs(number(row, "forecast_final") - max(number(row, "committed"), number(row, "actual_to_date"))) < 0.01 for row in promotions), None, None),
        ("forecast_improves_naive", metrics["forecast_value_add"] > 0, metrics["forecast_value_add"], 0),
        ("forecast_wape_within_target", metrics["latest_wape"] <= 0.08, metrics["latest_wape"], 0.08),
        ("forecast_bias_within_target", abs(metrics["latest_bias"]) <= 0.03, metrics["latest_bias"], 0.03),
        ("base_scenario_ties_outlook", abs(metrics["scenarios"]["base"] - metrics["fy_outlook"]) < 0.01, metrics["scenarios"]["base"], metrics["fy_outlook"]),
    ]
    return [
        {"check": name, "status": "PASS" if passed else "FAIL", "observed": observed, "expected": expected}
        for name, passed, observed, expected in checks
    ]


def analyse(data_dir: Path) -> dict[str, Any]:
    data = load_data(data_dir)
    metrics = calculate_metrics(data)
    checks = run_checks(data, metrics)
    return {
        "metrics": metrics,
        "checks": checks,
        "model_status": "PASS" if all(check["status"] == "PASS" for check in checks) else "FAIL",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    result = analyse(args.data_dir)
    rendered = json.dumps(result, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(f"{rendered}\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
