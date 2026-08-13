# Data Dictionary

## Dataset map

| File | Grain | Rows | Primary key | Main purpose |
|---|---|---:|---|---|
| `sales_data.csv` | Month × stockist × SKU | 576 | `month + stockist + sku` | Forecasting, phasing and GP outlook |
| `sku_master.csv` | SKU | 12 | `sku` | Product economics and replenishment controls |
| `inventory_snapshot.csv` | SKU at reporting date | 12 | `sku` | Availability, cover, PO need and risk |
| `order_control.csv` | Sales-order line | 36 | `line_id` | Allocation, pricing, delivery and revenue exposure |
| `promotion_spend.csv` | Campaign | 12 | `campaign_id` | Spend, incremental GP, ROI and Finance approval |

## Relationship keys

```mermaid
flowchart LR
    SKU[sku] --> SALES[sales_data]
    SKU --> INVENTORY[inventory_snapshot]
    SKU --> ORDERS[order_control]
    STOCKIST[stockist] --> SALES
    STOCKIST --> ORDERS
    STOCKIST --> PROMO[promotion_spend]
    BRAND[brand] --> SALES
    BRAND --> PROMO
```

## `sales_data.csv`

| Field group | Fields | Description |
|---|---|---|
| Keys | `month`, `stockist`, `sku` | Lowest-level sales planning record |
| Dimensions | `tier`, `brand`, `category`, `status` | Segment and actual / forecast boundary |
| Demand inputs | `actual_units`, `budget_units`, `baseline_forecast_units`, `promo_uplift` | Core planning inputs |
| Forecast output | `latest_forecast_units`, `forecast_revenue`, `baseline_forecast_revenue` | Latest unit and value outlook |
| Accuracy | `forecast_error_units`, `absolute_error_units`, `naive_3m_units`, `budget_error_units` | Backtest measures |
| Economics | `actual_revenue`, `budget_revenue`, `gp_outlook` | Revenue and gross-profit values |

## `sku_master.csv`

| Field group | Fields | Description |
|---|---|---|
| Identity | `sku`, `brand`, `product`, `category` | Product hierarchy |
| Economics | `list_price`, `unit_cost` | Revenue and GP calculations |
| Supply controls | `lead_time_weeks`, `safety_stock_weeks`, `case_pack` | Cover and PO rules |
| Current inputs | `dc_soh`, `open_po`, `reserved` | Inventory position |

## `inventory_snapshot.csv`

| Field | Description |
|---|---|
| `net_available` | DC SOH + open PO − reserved |
| `safety_stock` | Forward monthly demand × safety weeks / 4.33 |
| `allocatable_qty` | Quantity available after protecting safety stock |
| `weeks_cover` | Net available divided by weekly forecast |
| `target_cover` | Lead time + safety-stock weeks |
| `cover_gap` | Weeks cover − target cover |
| `recommended_po` | Eight-week net need rounded to case pack |
| `risk` | STOCKOUT, AT RISK, HEALTHY or EXCESS |

## `order_control.csv`

| Field group | Fields | Description |
|---|---|---|
| Keys | `line_id`, `amalgamation_group`, `sap_sales_order` | Order and shipment grouping |
| Demand | `requested_qty`, `allocated_qty`, `backorder_qty` | Allocation result |
| Service | `fill_rate`, `requested_delivery`, `revised_eta`, `delivery_risk` | Customer-service exposure |
| Commercial | `contract_price`, `sap_price`, `price_variance`, `pricing_issue` | Price validation |
| Decision | `priority_score`, `revenue_at_risk`, `owner` | Action priority and accountability |

## `promotion_spend.csv`

| Field group | Fields | Description |
|---|---|---|
| Plan | `budget`, `committed`, `actual_to_date`, `forecast_final` | Spend control |
| Value | `incremental_units`, `gp_per_unit`, `gp_realisation`, `incremental_gp` | Incremental economics |
| Governance | `spend_roi`, `finance_approved`, `status` | Approval and exception status |
