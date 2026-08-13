# Project Design

## Project purpose

Sales, inventory, orders and promotional spend are different datasets, but they describe the same commercial system. The project was created to show how one change in demand should flow through stock cover, customer allocation, revenue exposure and Finance decisions.

The design objective was therefore not “build a dashboard.” It was:

> Create a traceable path from source data to a management decision.

## Decision framework

```mermaid
flowchart TD
    A[What will we sell?] --> B[Can available stock support it?]
    B --> C{Is supply constrained?}
    C -- No --> D[Release and monitor orders]
    C -- Yes --> E[Apply allocation priority]
    E --> F[Set backorder, ETA and owner]
    D --> G[Review commercial spend]
    F --> G
    G --> H{Does activity create sufficient GP?}
    H -- Yes --> I[Approve and track]
    H -- No --> J[Rephase or stop]
```

## Data design

The model uses three operational grains:

1. Month × stockist × SKU for sales and forecasting.
2. Sales-order line for allocation, pricing and delivery.
3. Campaign for promotional-spend governance.

SKU, brand and stockist dimensions connect these grains without aggregating away the detail required for action.

## Build sequence

### Step 1 — define outputs

The six dashboard KPIs were defined before any layout work:

- FY sell-in outlook;
- variance to budget;
- forecast WAPE;
- Forecast Value Add;
- service fill rate;
- order revenue at risk.

### Step 2 — build source tables

Product economics, demand, inventory, order and promotion fields were separated into controlled tables. Input fields remain distinct from calculated fields so formula lineage is visible.

### Step 3 — build forecasting controls

Latest forecast was compared with Budget and a Naïve 3M baseline over an identical backtest window. Accuracy is measured overall and by brand / stockist using WAPE, Bias and FVA.

### Step 4 — connect demand to inventory

Forward demand drives safety stock, weeks cover, target-cover gap and purchase-order need. This produces the allocatable quantity used by the order-control table.

### Step 5 — allocate and resolve

Allocation uses a visible priority score based on tier, committed promotion, inventory risk and order age. The output includes fill rate, backorder, revised ETA, revenue at risk and owner.

### Step 6 — govern commercial spend

Campaign value is assessed using forecast-final spend and incremental gross profit. GP/unit comes from the SKU master and GP realisation is controlled centrally.

### Step 7 — validate

Eleven workbook checks test reconciliation and business limits. A separate Python pipeline recalculates the same management metrics from the CSV files and runs four automated tests.

### Step 8 — communicate

The final dashboard leads with the management decision. Supporting tabs preserve the calculation chain, while the presentation converts the model into a concise commercial narrative.

## Technology choices

| Technology | Reason selected |
|---|---|
| Excel | Accessible, transparent formulas and practical weekly operating workflow |
| Python | Independent metric recalculation and automated business-rule tests |
| CSV | Portable source tables that can be inspected without Excel |
| PowerPoint | Executive narrative and visual explanation |
| Git / GitHub | Version control, documentation and public project packaging |

## Validation layers

```mermaid
flowchart LR
    A[Input controls<br/>types, keys, mappings]
    B[Calculation controls<br/>tie-outs and limits]
    C[Forecast controls<br/>WAPE, Bias and FVA]
    D[Independent tests<br/>Python recalculation]
    E[Visual QA<br/>dashboard and deck]

    A --> B --> C --> D --> E
```
