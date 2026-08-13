# Methodology

## 1. Sell-in outlook

The FY outlook combines actual revenue through July with the latest forecast from August to December.

```text
FY outlook = YTD actual revenue + forward forecast revenue
Variance % = FY outlook / FY budget - 1
```

The forecast starts from SKU × stockist baseline units. Promotion uplift is applied only to the campaign brand, stockist and month.

## 2. Forecast backtest

All methods are compared over April–July at SKU × stockist grain.

```text
Naïve 3M = average actual units from the previous three months
WAPE = sum(abs(forecast - actual)) / sum(actual)
Bias = sum(forecast - actual) / sum(actual)
FVA = Naïve WAPE - Latest WAPE
```

Control limits:

- WAPE ≤ 8%
- Absolute bias ≤ 3%
- FVA > 0

Results are also calculated by brand and stockist so aggregate accuracy cannot hide a segment-level bias.

## 3. Inventory health

```text
Net available = DC SOH + open PO - reserved
Safety stock = average monthly forecast × safety weeks / 4.33
Allocatable = max(0, net available - safety stock)
Weeks cover = net available / weekly forecast
Target cover = lead time + safety stock weeks
Recommended PO = eight-week net need rounded to case pack
```

Risk rules:

- `STOCKOUT`: net available ≤ 0
- `AT RISK`: weeks cover < lead time
- `EXCESS`: weeks cover > 12
- `HEALTHY`: otherwise

## 4. Order allocation

The allocation priority score combines:

- stockist tier points;
- committed promotion points;
- inventory-risk points;
- capped order-age points.

Lines are allocated by SKU and descending priority. Allocated quantity never exceeds requested quantity or the SKU’s allocatable stock. Every partial line receives a backorder quantity, revised ETA and owner.

## 5. Commercial spend

```text
Forecast final spend = max(committed spend, actual to date)
GP / unit = average brand list price - average brand unit cost
Incremental GP = incremental units × GP / unit × GP realisation
Spend ROI = (incremental GP - forecast final spend) / forecast final spend
```

GP realisation is controlled by Finance. Campaign status prioritises pending approval, overspend and low ROI before returning `ON TRACK`.

## 6. Scenario model

The scenario engine applies demand and supply realisation to forward revenue while keeping YTD actuals fixed.

```text
Scenario FY revenue = YTD actual + forward revenue × demand multiplier × supply realisation
```

- Downside: 92% demand × 92% supply
- Base: 100% × 100%
- Upside: 106% demand × 98% supply

## 7. Governance

Eleven automated checks validate row counts, master-data coverage, allocation boundaries, spend calculations, forecast improvement, WAPE, bias and scenario tie-out. Model status is PASS only when every check passes.
