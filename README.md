# Luxe Commercial & Inventory Control Tower

**Sales forecasting · Inventory allocation · Order exceptions · Commercial-spend governance**

An end-to-end commercial analytics project that turns sales, stock, order and promotion data into one decision system for weekly management.

![Executive dashboard](assets/dashboard.png)

## Why I built this project

Commercial teams often manage four connected decisions in separate files:

- Demand outlook and phasing
- Stock availability and replenishment
- Allocation priority under constrained supply
- Gross-profit return from commercial spend

When those questions are separated, a forecast update does not immediately change the inventory, allocation or spend decision. This project connects them through one controlled workflow.

```mermaid
flowchart LR
    A[Sales actuals<br/>budget and forecast] --> E[Commercial<br/>Control Tower]
    B[Inventory<br/>SOH, PO and reserves] --> E
    C[Order lines<br/>price and delivery] --> E
    D[Promotion plan<br/>spend and units] --> E

    E --> F[Forecast decision<br/>rephase demand]
    E --> G[Service decision<br/>allocate stock]
    E --> H[Cash decision<br/>replenish or redeploy]
    E --> I[Spend decision<br/>approve or rephase]
```

The project is designed backward from management decisions: every material exception must end with evidence, an owner and a clear action.

## Project at a glance

| Area | Coverage |
|---|---:|
| Reporting period | Jan–Dec 2026 |
| Sales grain | Month × stockist × SKU |
| Sales records | 576 |
| Portfolio | 12 SKUs across 4 brands |
| Stockists | 4 across three service tiers |
| Open order lines | 36 |
| Promotion activities | 12 |
| Workbook controls | 11 PASS / FAIL checks |
| Python tests | 4 |

## Data structure

Five connected tables drive the analysis. `sku` links product economics and inventory; `stockist` links demand and service priority; campaign and order keys preserve operational detail.

```mermaid
erDiagram
    SKU_MASTER ||--o{ SALES_DATA : "sku"
    SKU_MASTER ||--|| INVENTORY_SNAPSHOT : "sku"
    SKU_MASTER ||--o{ ORDER_CONTROL : "sku"
    STOCKIST ||--o{ SALES_DATA : "stockist"
    STOCKIST ||--o{ ORDER_CONTROL : "stockist"
    STOCKIST ||--o{ PROMOTION_SPEND : "stockist"
    BRAND ||--o{ SKU_MASTER : "brand"
    BRAND ||--o{ PROMOTION_SPEND : "brand"

    SKU_MASTER {
        string sku PK
        string brand
        number list_price
        number unit_cost
        number lead_time_weeks
        number safety_stock_weeks
    }
    SALES_DATA {
        date month
        string stockist
        string sku
        number actual_units
        number budget_units
        number latest_forecast_units
        number forecast_error_units
    }
    INVENTORY_SNAPSHOT {
        string sku PK
        number net_available
        number weeks_cover
        number recommended_po
        string risk
    }
    ORDER_CONTROL {
        string line_id PK
        string stockist
        string sku
        number requested_qty
        number allocated_qty
        number revenue_at_risk
    }
    PROMOTION_SPEND {
        string campaign_id PK
        string brand
        string stockist
        number forecast_final
        number incremental_gp
        number spend_roi
    }
```

Detailed fields and business keys are documented in the [data dictionary](docs/data_dictionary.md).

## How I built it

```mermaid
flowchart LR
    A[1. Frame the decisions<br/>forecast, service, cash, spend]
    B[2. Design the grain<br/>keys, dimensions, controls]
    C[3. Build the engine<br/>forecast, cover, allocation, ROI]
    D[4. Validate<br/>backtest, tie-outs, limits]
    E[5. Communicate<br/>dashboard, deck, repository]

    A --> B --> C --> D --> E
```

### 1. Frame the management decisions

I defined the outputs before building the dashboard: FY outlook, forecast quality, stock risk, service fill, revenue exposure and promotion ROI.

### 2. Design the data model

I set the lowest useful grain for each process and created shared SKU, brand and stockist keys. This allows one forecast change to flow into cover, allocation and commercial decisions.

### 3. Build the calculation engine

- Latest forecast = baseline units × promotion uplift
- Inventory = net availability, safety stock, cover gap and recommended PO
- Allocation = stockist tier + promotion commitment + risk + order age
- Commercial spend = forecast-final spend, incremental GP and ROI

### 4. Validate before presenting

The model backtests Naïve 3M, Budget and Latest Forecast over the same April–July window. Eleven workbook controls and four Python tests check calculation integrity and business limits.

### 5. Package the outputs

The finished project includes an Excel decision model, PowerPoint narrative, repository CSV files, Python validation pipeline and supporting methodology.

Read the detailed [project design and build sequence](docs/project_design.md).

## Tools and what each one does

| Tool | Role in the project |
|---|---|
| Microsoft Excel | Formula-driven operating model, scenario selector, controls and dashboard |
| Python 3.11 | Recalculate KPIs and validate business rules from CSV files |
| PowerPoint | Convert analysis into a concise management narrative |
| Git | Version control and reproducible project history |
| GitHub | Portfolio publishing, documentation and deliverable access |

The Python pipeline uses only the standard library, so the analysis can run without third-party packages.

## What the analysis found

| Management signal | Result | Decision |
|---|---:|---|
| FY sell-in outlook | NZ$7.34m | Run the base plan at +3.7% vs budget |
| Forecast WAPE | 5.0% | Retain the latest method; tune brand bias |
| Forecast Value Add | +0.9%p | Latest forecast outperforms Naïve 3M |
| Service fill rate | 67.7% | Protect Tier 1 and committed promotions |
| Revenue at risk | NZ$50.3k | Close backorder, ETA and pricing exceptions |
| Promotion ROI | 31.4% | Resolve two overspends and one Finance approval |

The central insight is the gap between healthy demand and constrained service. The operating priority is to protect committed demand, confirm inbound supply and close every partial allocation with a revised ETA and owner.

## Forecast quality

The latest method is measured against two baselines at SKU × stockist grain.

| Method | WAPE | Bias | FVA vs Naïve |
|---|---:|---:|---:|
| Naïve 3M | 5.9% | -3.5% | — |
| Budget | 7.1% | -1.7% | -1.3%p |
| Latest Forecast | **5.0%** | **+0.7%** | **+0.9%p** |

![Forecast accuracy lab](assets/forecast_lab.png)

## Scenario planning

| Scenario | FY revenue | vs budget | Management response |
|---|---:|---:|---|
| Downside | NZ$6.83m | -3.6% | Freeze incremental demand; protect Tier 1 |
| Base | NZ$7.34m | +3.7% | Run current phasing; close exceptions |
| Upside | NZ$7.47m | +5.5% | Confirm supply before activating upside |

![Scenario and forecast bridge](assets/scenario.png)

## From analysis to action

| Inventory and replenishment | Order allocation and exceptions |
|---|---|
| ![Inventory model](assets/inventory_control.png) | ![Order control](assets/order_control.png) |

![Promotion-spend control](assets/promotion_spend.png)

The model keeps the operational chain visible:

```mermaid
flowchart LR
    A[Forecast change] --> B[Cover and PO need]
    B --> C[Allocatable quantity]
    C --> D[Order fill and backorder]
    D --> E[Revenue at risk]
    E --> F[Owner, ETA and decision]
```

## Workbook map

| Tab | Purpose |
|---|---|
| `00_README` | Model purpose, controls and navigation |
| `01_Dashboard` | Six management KPIs and exception agenda |
| `02_Sales_Phase` | Actual / forecast phasing and stockist gaps |
| `03_Inventory` | Cover, target gap, value, inbound ETA and owner |
| `04_Order_Control` | Allocation, backorder, price, delivery and owner |
| `05_Promo_Spend` | Forecast spend, incremental GP and ROI |
| `06_Sales_Data` | 576-row sales and forecast table |
| `07_Master_Data` | Product economics, targets and scenario selector |
| `08_Checks` | Eleven reconciliation and business-rule controls |
| `09_Forecast_Lab` | WAPE, bias and FVA by month and segment |
| `10_Scenario` | Downside / base / upside and forecast bridge |

## Repository structure

```text
assets/          Excel model screenshots
data/            sales, SKU, inventory, order and promotion tables
deliverables/    Excel control tower and portfolio presentation
docs/            project design, methodology and data dictionary
reports/         reference metrics
src/             standard-library Python analysis pipeline
tests/           business-rule validation tests
```

## Run the analysis

```bash
python -m pip install -e .
luxe-control-tower --data-dir data --output reports/analysis_output.json
python -m unittest discover -s tests -v
```

## Deliverables

- [Excel control tower](deliverables/Luxe_Commercial_Control_Tower_Soyeon_Im.xlsx)
- [Portfolio presentation](deliverables/Luxe_Commercial_Control_Tower_Portfolio_Deck_Soyeon_Im.pptx)
- [Project design](docs/project_design.md)
- [Methodology](docs/methodology.md)
- [Data dictionary](docs/data_dictionary.md)

## Author

Soyeon Im — sales operations, SAP order management, commercial reporting, luxury retail and data analysis.
