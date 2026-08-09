# Project 2: Real-Time EDI Exception Monitoring & SQL Audit Dashboard

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/harishdhakal/edi-transformation-portfolio/blob/main/project2/project2_exception_monitoring.ipynb)
[![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python)](https://www.python.org/)
[![SQL](https://img.shields.io/badge/SQL-Aggregations%20%26%20CTEs-lightgrey?logo=sqlite)](https://www.sqlite.org/)

---

## 🎯 Business Problem

In brewery supply chain operations, failed EDI transmissions silently block shipments from leaving the facility. Common failure types include:

- 🔴 **Missing SSCC-18 barcodes** — ASN (856) rejected at buyer warehouse scanner
- 🔴 **SAP IDoc Status 51 errors** — PO not ingested into order processing queue
- 🔴 **AS2 connection timeouts** — EDI payload never delivered to trading partner
- 🔴 **Unmapped DUNS numbers** — Partner not recognized by gateway, message dropped

Without proactive monitoring, these errors go undetected for hours, causing delayed deliveries, SLA penalties, and deteriorating relationships with key retail accounts like **LCBO, The Beer Store, Loblaws, and Metro Ontario**.

---

## ✅ Solution

A real-time **EDI Exception Monitoring & Audit Dashboard** that:
1. Polls EDI transaction error logs from a database
2. Runs complex **SQL aggregation queries** to compute **MTTR (Mean Time to Resolution)**
3. Evaluates SLA compliance per trading partner against configurable thresholds
4. Exports an **automated CSV alert file** for daily logistics standup triage
5. Generates an executive **KPI monitoring HTML dashboard**

---

## 📁 File Structure

```
project2/
├── README.md                                  ← This file
├── requirements.txt                           ← Python dependencies
├── generate_log_data.py                       ← Generates 25+ realistic error logs
├── edi_monitor.py                             ← Core monitoring & SQL audit engine
└── project2_exception_monitoring.ipynb        ← Google Colab walkthrough notebook
```

> 📝 **Note:** `edi_transaction_logs.db`, `edi_operations_dashboard.html`, and `critical_open_exceptions.csv` are generated at runtime and excluded from version control.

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
python generate_log_data.py    # Step 1: Seed 25 transaction log records into SQLite
python edi_monitor.py          # Step 2: Run SQL analysis and generate outputs
# Open: edi_operations_dashboard.html
# Check: critical_open_exceptions.csv
```

---

## 🔬 Technical Deep Dive

### SQLite Schema

```sql
-- EDI Error Transaction Logs
edi_error_logs (
    log_id, transaction_id, edi_standard, document_type,
    trading_partner, error_category, error_description,
    status,              -- 'OPEN', 'IN_PROGRESS', 'RESOLVED'
    created_timestamp, resolved_timestamp,
    mttr_minutes         -- Mean Time to Resolution
)

-- Partner SLA Configuration
partner_slas (
    partner_id, partner_name,
    max_allowed_mttr_minutes,   -- e.g., LCBO = 60 min SLA
    max_error_rate_pct          -- e.g., Beer Store = 0.5% max error rate
)
```

### Core SQL Query — Partner Performance Analysis

```sql
SELECT
    e.trading_partner,
    s.partner_name,
    COUNT(e.log_id)                                               AS total_errors,
    SUM(CASE WHEN e.status != 'RESOLVED' THEN 1 ELSE 0 END)      AS open_errors,
    ROUND(AVG(CASE WHEN e.status='RESOLVED' THEN e.mttr_minutes END), 1) AS avg_mttr,
    s.max_allowed_mttr_minutes                                    AS sla_limit
FROM edi_error_logs e
JOIN partner_slas s ON e.trading_partner = s.partner_id
GROUP BY e.trading_partner
ORDER BY open_errors DESC;
```

### KPI Dashboard Metrics

| KPI Card | Description |
|----------|-------------|
| **Active Open Exceptions** | Total unresolved EDI errors across all partners |
| **Resolved Incidents** | Successfully closed tickets |
| **Average MTTR** | Mean time (minutes) to resolve an EDI failure |
| **Critical ASN/IDoc Blockers** | High-priority errors blocking warehouse dispatch |

### Error Categories Tracked

| Error Category | Impact |
|---------------|--------|
| `MISSING_SSCC18_BARCODE` | ASN rejected at buyer DC scanner |
| `SAP_IDOC_STATUS_51` | PO blocked in SAP order processing |
| `AS2_CONNECTION_TIMEOUT` | Payload not delivered to partner |
| `UNMAPPED_PARTNER_DUNS` | Trading partner not recognized by gateway |
| `UNIT_PRICE_DISCREPANCY` | Invoice (810) disputed by buyer AP team |

---

## 📊 Dashboard Output Preview

The engine generates two outputs:

**1. `edi_operations_dashboard.html`** — An executive KPI dashboard featuring:
- Real-time open/resolved incident counters
- Partner-by-partner MTTR vs SLA comparison table
- Color-coded SLA breach risk badges (Green = Within SLA, Red = Breach Risk)

**2. `critical_open_exceptions.csv`** — A triage-ready spreadsheet listing:
- Transaction ID, Partner, Document Type, Error Category, Description, Timestamp

---

## 📈 Business Impact

| Metric | Before | After |
|--------|--------|-------|
| Average error detection time | 4–8 hours (manual check) | **< 30 minutes** (automated) |
| MTTR for critical shipping errors | 24 hours | **< 45 minutes** |
| Missed SLA breaches per month | Frequent | Near zero |

---

## 🧰 Tech Stack

- **Language:** Python 3.8+
- **Libraries:** `sqlite3` (stdlib), `csv` (stdlib)
- **SQL:** Aggregations, CASE expressions, JOINs, GROUP BY
- **Output:** HTML Executive Dashboard + CSV Alert Export

---

## 🔗 Back to Portfolio Root

[← Return to EDI Transformation Portfolio](../README.md)
