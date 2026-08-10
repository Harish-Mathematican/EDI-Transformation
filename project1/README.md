# Project 1: Automated EDI 850/856 Payload Reconciliation Engine

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Harish-Mathematican/EDI-Transformation/blob/main/project1/project1_edi_validation.ipynb)
[![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python)](https://www.python.org/)
[![EDI](https://img.shields.io/badge/EDI-ANSI%20X12%20850%2F856-orange)](https://x12.org/)

---

## 🎯 Business Problem

In brewery supply chain operations (e.g., Labatt Breweries of Canada), incoming customer **Purchase Orders (EDI 850)** from major buyers like **LCBO, The Beer Store, Loblaws, and Costco** must precisely match the outgoing **Advance Shipping Notices (EDI 856)** and internal **SAP SD/MM staging table records**.

Any discrepancy — a short-shipped case of Budweiser, a wrong GTIN barcode, or a unit price mismatch — results in:
- 🚫 Shipment delays and delivery rejections at buyer warehouses
- 💸 Expensive retailer vendor chargebacks
- ❌ Failed UAT sign-offs during ERP integration testing

---

## ✅ Solution

An automated **Python EDI Parser + SQL Reconciliation Engine** that:
1. Parses raw **ANSI X12 EDI 850** and **856** transaction files
2. Connects to an **SQLite database** simulating SAP SD/MM IDoc staging tables
3. Validates every line item (quantity, price, GTIN/SKU) against the SAP records
4. Flags discrepancies (quantity mismatch, price variance, partial shipment, missing PO lines)
5. Generates an interactive **HTML Audit Report** for business and IT teams

---

## 📁 File Structure

```
project1/
├── README.md                          ← This file
├── requirements.txt                   ← Python dependencies
├── generate_sample_data.py            ← Generates EDI files & SQLite staging DB
├── edi_validator.py                   ← Core Python parser & reconciliation engine
├── project1_edi_validation.ipynb      ← Google Colab walkthrough notebook
└── data/
    ├── sample_edi_850.edi             ← Raw ANSI X12 850 Purchase Order
    └── sample_edi_856.edi             ← Raw ANSI X12 856 Advance Shipping Notice
```

---

## ⚙️ How to Run

### Option A: Google Colab (Recommended — No Install Needed)

1. Click the **Open in Colab** badge above
2. In Colab, upload `edi_validator.py` and `generate_sample_data.py` to the Colab file panel
3. Click **Runtime → Run all**
4. Download and open `reconciliation_report.html` to view the audit results

### Option B: Local Python

```bash
# From the project1 directory:
pip install -r requirements.txt
python generate_sample_data.py   # Step 1: Create sample EDI files and SQLite DB
python edi_validator.py          # Step 2: Parse, reconcile, and generate HTML report
# Then open: reconciliation_report.html
```

---

## 🔗 Back to Portfolio Root

[← Return to EDI Transformation Portfolio](../README.md)


---

## 🛡️ Disclaimer

> **Educational Disclaimer:** *This project is an independent portfolio case study built for educational and demonstration purposes. All datasets, transactions, customer names, and operational metrics are simulated to demonstrate data engineering, supply chain, and EDI analysis capabilities. This project is not affiliated with, sponsored by, or endorsed by Labatt Breweries of Canada, Anheuser-Busch InBev, LCBO, The Beer Store, Loblaws, or any other mentioned entity.*
