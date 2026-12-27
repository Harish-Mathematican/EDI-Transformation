# Project 4: Sales & EDI Operations EDA

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Harish-Mathematican/EDI-Transformation/blob/main/project4/source-code/sales_and_edi_analysis.ipynb)
![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-2.x-150458?logo=pandas&logoColor=white)
![Jupyter](https://img.shields.io/badge/Jupyter-Notebook-orange?logo=jupyter&logoColor=white)
![Domain](https://img.shields.io/badge/Domain-Brewing%20%7C%20CPG-green)
![EDI](https://img.shields.io/badge/EDI-850%20%7C%20855%20%7C%20856%20%7C%20846-informational)
![Status](https://img.shields.io/badge/Status-Complete-brightgreen)

---

## ⚡ Quick Launch in Google Colab

Click the badge below to open and run the complete EDA project instantly in **Google Colab** with interactive charts and automated dataset downloading:

[<img src="https://colab.research.google.com/assets/colab-badge.svg" height="35" alt="Open In Colab">](https://colab.research.google.com/github/Harish-Mathematican/EDI-Transformation/blob/main/project4/source-code/sales_and_edi_analysis.ipynb)

---

## Project Overview

This project explores a made-up dataset for **Cedar Bay Beverages**, an invented drinks company, using pandas and charts.

The analysis covers three interconnected business domains:

| Domain | Description |
|---|---|
| **Sales & Revenue** | Order volumes, revenue trends, discount analysis, trading partner performance |
| **EDI Operations** | Transaction compliance, ASN accuracy, acknowledgment rates, manual vs EDI orders |
| **Production & Inventory** | Brew batch efficiency, QA outcomes, warehouse inventory health |

---

## Why EDI? — Business Context

**Electronic Data Interchange (EDI)** is the backbone of the Canadian beverage and consumer packaged goods (CPG) supply chain. A drinks company exchanges many digital documents with retailers (Northshop, Cork & Cask, Rive Sud Vins), grocery chains (Green Basket, Family Grocer, Value Mart), and food service partners (Quick Plate Group, Campus Dining).

This project directly models four key EDI transaction sets:

| Transaction Set | Description | Dataset |
|---|---|---|
| **EDI 850** | Purchase Order sent from retailer to brewery | `fact_orders.csv` |
| **EDI 855** | Purchase Order Acknowledgment sent back to retailer | `fact_orders.csv` (ack_status column) |
| **EDI 856** | Advance Ship Notice (ASN) sent when goods leave the warehouse | `fact_shipments.csv` |
| **EDI 846** | Inventory Inquiry/Advice exchanged with trading partners | `fact_inventory.csv` |

Understanding how to analyze EDI data — compliance rates, acknowledgment rates, ASN lead times, and data discrepancies — is a core competency for EDI Analysts and Coordinators in the CPG industry.

---

## Dataset Schema

```
dim_products.csv      -- Product catalog: 20 beer SKUs (style, ABV, pricing)
dim_customers.csv     -- Trading partners: 20 Canadian retailers/distributors
                         with EDI standard (X12 / EDIFACT), capability, and tier
dim_date.csv          -- Calendar: fiscal week, season, holidays (2024)
fact_orders.csv       -- 108 orders | EDI 850 / 855 fields
fact_shipments.csv    -- 100 shipments | EDI 856 ASN fields
fact_production.csv   -- 60 brew batches | two sites: London ON, Kelowna BC
fact_inventory.csv    -- 56 snapshots | EDI 846 fields | 4 warehouses
```

### Entity Relationship Diagram

```
dim_products ─────┬──── fact_orders ────── fact_shipments
                  │         │
dim_customers ────┤         │
                  │         │
dim_date ─────────┘
                  │
                  └──── fact_production
                  │
                  └──── fact_inventory
```

---

## Key Skills Demonstrated

- **EDI Domain Knowledge**: Understanding of X12 850/855/856/846 transaction sets and their role in supply chain operations
- **Data Cleaning**: Handling null values, rejected transactions, backordered records, and transmission failures
- **Multi-Table Analysis**: Merging 7 related tables using pandas `merge()`
- **KPI Engineering**: Computing EDI compliance rate, ASN on-time %, acknowledgment rate, production efficiency
- **Data Visualization**: 17+ charts using matplotlib and seaborn across sales, EDI operations, and production domains
- **Business Intelligence**: Converting raw data into actionable insights for commercial and supply chain teams

---

## Project Structure

```
project4/
├── README.md                          <-- Project overview & documentation
├── requirements.txt                   <-- Python dependencies
├── .gitignore                         <-- Git tracking exclusions
├── LICENSE                            <-- MIT License
└── source-code/
    ├── sales_and_edi_analysis.ipynb       <-- Main Jupyter & Colab analysis notebook
    └── datasets/
        ├── dim_products.csv
        ├── dim_customers.csv
        ├── dim_date.csv
        ├── fact_orders.csv
        ├── fact_shipments.csv
        ├── fact_production.csv
        └── fact_inventory.csv
```

---

## How to Run

### Option 1: Google Colab (Zero Installation)
Simply click the **[Open In Colab](https://colab.research.google.com/github/Harish-Mathematican/EDI-Transformation/blob/main/project4/source-code/sales_and_edi_analysis.ipynb)** link at the top of this page. The notebook will load directly in Google Colab and automatically download the dataset files!

### Option 2: Local Jupyter Notebook
1. **Clone the repository:**
   ```bash
   git clone https://github.com/Harish-Mathematican/EDI-Transformation.git
   cd "EDI-Transformation/project4"
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Launch Jupyter Notebook:**
   ```bash
   cd source-code
   jupyter notebook sales_and_edi_analysis.ipynb
   ```

4. **Run all cells:**
   From the Jupyter menu: **Kernel > Restart & Run All**

---

## Notebook Sections

| Section | Description |
|---|---|
| 1. Business Context | Company overview, EDI transaction set mapping, dataset schema |
| 2. Data Import & Exploration | Load and inspect all 7 tables |
| 3. Data Quality & Cleaning | Missing values, EDI failures, QA rejections, data validation |
| 4. Data Transformation | Revenue, profit, EDI compliance %, lead times, efficiency |
| 5. Sales & Revenue Insights | 8 visualizations across product, region, season, and payment |
| 6. EDI Operations Insights | 5 visualizations: compliance, ASN accuracy, transaction volume |
| 7. Production & Inventory | 4 visualizations: batch efficiency, QA rate, inventory health |
| 8. Advanced Exercises | 5 exercises with full business-contextualized solutions |

---

## Sample Insights

- July is the best month and Q4 is the best quarter
- About 90% of fulfilled orders arrive by EDI; three customers still order by hand
- Swift Parcel is on time most often (96%) and Trans-Lake least often (63%)
- EDI orders did not ship faster than manual orders in this data
- Harbour Hill IPA (June) and Abbey Lane Blonde (November) reached critical stock

---

## Tools & Technologies

| Tool | Purpose |
|---|---|
| Python 3.10+ | Core programming language |
| pandas | Data manipulation, merging, aggregation |
| matplotlib | Base charting library |
| seaborn | Statistical visualizations |
| Jupyter Notebook / Google Colab | Interactive analysis environment |

---

## About this project

A personal practice project. Cedar Bay Beverages, its customers, carriers, products and every number are invented.
