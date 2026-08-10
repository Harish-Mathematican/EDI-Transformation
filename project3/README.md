# Project 3: B2B Trading Partner Data Migration & Schema ETL Pipeline

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Harish-Mathematican/EDI-Transformation/blob/main/project3/project3_partner_migration.ipynb)
[![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python)](https://www.python.org/)
[![ETL](https://img.shields.io/badge/ETL-Extract%20Transform%20Load-purple)](https://en.wikipedia.org/wiki/Extract,_transform,_load)

---

## 🎯 Business Problem

During an **EDI gateway or ERP migration project** (e.g., moving Labatt Breweries from a legacy EDI translator to a modern cloud B2B integration platform), all existing trading partner accounts must be migrated to the new system.

---

## 📁 File Structure

```
project3/
├── README.md                              ← This file
├── requirements.txt                       ← Python dependencies
├── generate_legacy_data.py                ← Generates messy raw legacy CSV
├── partner_migration_etl.py               ← Core ETL engine
├── project3_partner_migration.ipynb       ← Google Colab walkthrough notebook
└── data/
    └── legacy_partners.csv                ← Sample legacy partner data (with flaws)
```

---

## ⚙️ How to Run

### Option A: Google Colab (Recommended)

1. Click the **Open in Colab** badge above
2. Upload `partner_migration_etl.py` and `generate_legacy_data.py` to the Colab file panel
3. Upload `data/legacy_partners.csv` into a `data/` subfolder in Colab
4. Click **Runtime → Run all**
5. Download `partner_migration_report.html` and `migration_quarantine.json` to review results

### Option B: Local Python

```bash
# From the project3 directory:
pip install -r requirements.txt
python generate_legacy_data.py      # Step 1: Create raw legacy CSV with intentional flaws
python partner_migration_etl.py     # Step 2: Run ETL pipeline
# Open:  partner_migration_report.html  (success report)
# Check: migration_quarantine.json      (defective records)
```

---

## 🔗 Back to Portfolio Root

[← Return to EDI Transformation Portfolio](../README.md)


---

## 🛡️ Disclaimer

> **Educational Disclaimer:** *This project is an independent portfolio case study built for educational and demonstration purposes. All datasets, transactions, customer names, and operational metrics are simulated to demonstrate data engineering, supply chain, and EDI analysis capabilities. This project is not affiliated with, sponsored by, or endorsed by Labatt Breweries of Canada, Anheuser-Busch InBev, LCBO, The Beer Store, Loblaws, or any other mentioned entity.*
