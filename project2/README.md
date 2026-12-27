# Project 2: EDI Exception Monitoring & SQL Audit Dashboard

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Harish-Mathematican/EDI-Transformation/blob/main/project2/project2_exception_monitoring.ipynb)
[![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python)](https://www.python.org/)
[![SQL](https://img.shields.io/badge/SQL-Aggregations%20%26%20CTEs-lightgrey?logo=sqlite)](https://www.sqlite.org/)

---

## 🎯 Business Problem

In brewery supply chain operations, failed EDI transmissions silently block shipments from leaving the facility. Common failure types include:

- 🔴 **Missing SSCC-18 barcodes** — ASN (856) rejected at buyer warehouse scanner
- 🔴 **SAP IDoc Status 51 errors** — PO not ingested into order processing queue
- 🔴 **AS2 connection timeouts** — EDI payload never delivered to trading partner
- 🔴 **Unmapped DUNS numbers** — Partner not recognized by gateway, message dropped

---

## 📁 File Structure

```
project2/
├── README.md                                  ← This file
├── requirements.txt                           ← Python dependencies
├── generate_log_data.py                       ← Generates 25 made-up error logs
├── edi_monitor.py                             ← Core monitoring & SQL audit engine
└── project2_exception_monitoring.ipynb        ← Google Colab walkthrough notebook
```

---

## ⚙️ How to Run

### Option A: Google Colab (Recommended)

1. Click the **Open in Colab** badge above
2. Upload `edi_monitor.py` and `generate_log_data.py` to the Colab file panel
3. Click **Runtime → Run all**
4. Download and open `edi_operations_dashboard.html` to view the dashboard

### Option B: Local Python

```bash
# From the project2 directory:
pip install -r requirements.txt
python3 generate_log_data.py    # Step 1: Seed 25 transaction log records into SQLite
python3 edi_monitor.py          # Step 2: Run SQL analysis and generate outputs
# Open: edi_operations_dashboard.html
# Check: critical_open_exceptions.csv
```

---

## 🔗 Back to Portfolio Root

[← Return to EDI Transformation Portfolio](../README.md)

---

## About this project

A personal practice project. Cedar Bay Beverages, its customers, carriers, products and every number are invented.
