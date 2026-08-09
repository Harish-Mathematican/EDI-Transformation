# Project 3: B2B Trading Partner Data Migration & Schema ETL Pipeline

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/harishdhakal/edi-transformation-portfolio/blob/main/project3/project3_partner_migration.ipynb)
[![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python)](https://www.python.org/)
[![ETL](https://img.shields.io/badge/ETL-Extract%20Transform%20Load-purple)](https://en.wikipedia.org/wiki/Extract,_transform,_load)

---

## 🎯 Business Problem

During an **EDI gateway or ERP migration project** (e.g., moving Labatt Breweries from a legacy EDI translator to a modern cloud B2B integration platform), all existing trading partner accounts must be migrated to the new system.

Common data quality problems in legacy exports include:
- 🔴 **Invalid DUNS numbers** — Malformed or non-9-digit identifiers
- 🔴 **Truncated GLN codes** — Location numbers shorter than 13 digits
- 🔴 **Incorrect protocol settings** — Partners listed as AS2 but actually using SFTP
- 🔴 **Missing or misformatted email contacts** — Delivery notifications break silently

Loading these defective records directly into the new gateway causes:
- ❌ Partner connections failing immediately on go-live
- ❌ Mapping errors for all outbound documents (850, 856, 810)
- ❌ Emergency rollbacks on launch day

---

## ✅ Solution

A Python **Extract → Validate → Quarantine → Load → Report** ETL pipeline that:
1. Extracts raw legacy partner records from CSV
2. Applies **Regex-based validation** for DUNS and GLN formats
3. **Quarantines** defective records into `migration_quarantine.json` with failure reasons
4. Loads only valid accounts into a **normalized relational database schema**
5. Generates a **Migration Readiness HTML Report** for pre-go-live sign-off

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

> 📝 **Note:** `b2b_gateway_schema.db`, `partner_migration_report.html`, and `migration_quarantine.json` are generated at runtime and excluded from version control.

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

## 🔬 Technical Deep Dive

### Raw Input: Legacy Partners CSV (`legacy_partners.csv`)

| Field | Description | Validation Rule |
|-------|-------------|----------------|
| `partner_code` | Internal partner ID | Required |
| `company_name` | Legal company name | Required |
| `duns_number` | D-U-N-S business identifier | **Must be exactly 9 digits** |
| `gln_number` | Global Location Number | **Must be exactly 13 digits** |
| `comm_protocol` | AS2, SFTP, FTPS | Required |
| `supported_docs` | CSV list of EDI doc types | Required |

### Validation Rules (Python Regex)

```python
# 9-digit DUNS Number
re.match(r"^\d{9}$", duns.strip())

# 13-digit GLN Number
re.match(r"^\d{13}$", gln.strip())
```

### ETL Pipeline Flow

```
CSV Input
    │
    ▼
┌──────────────────┐
│  EXTRACT         │  Read rows from legacy_partners.csv
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  VALIDATE        │  Regex DUNS & GLN checks
└────────┬─────────┘
         │
    ┌────┴────┐
    │         │
    ▼         ▼
VALID      INVALID
    │         │
    ▼         ▼
┌──────┐ ┌──────────────────────┐
│LOAD  │ │QUARANTINE            │
│into  │ │migration_quarantine  │
│SQLite│ │.json with reasons    │
└──────┘ └──────────────────────┘
    │
    ▼
┌──────────────────┐
│ HTML REPORT      │  Migration readiness summary
└──────────────────┘
```

### Target Database Schema

```sql
-- Normalized B2B Gateway Partner Accounts
b2b_trading_partners (
    partner_id TEXT PRIMARY KEY,
    company_name TEXT,
    duns_number TEXT,          -- Validated 9-digit
    gln_number TEXT,           -- Validated 13-digit
    comm_protocol TEXT,        -- AS2 / SFTP / FTPS
    as2_id TEXT,
    endpoint_url TEXT,
    contact_email TEXT,
    migration_status TEXT,     -- 'READY_FOR_GO_LIVE'
    onboarded_timestamp TEXT
)

-- EDI Document Capability Mapping per Partner
partner_document_maps (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    partner_id TEXT REFERENCES b2b_trading_partners(partner_id),
    document_type TEXT,        -- '850', '856', '810', etc.
    is_active INTEGER          -- 1 = active
)
```

### Sample Quarantine Output

```json
[
  {
    "partner_code": "MET-004",
    "company_name": "Metro Ontario Inc",
    "reasons": ["Invalid DUNS Number: 'INVALID_DUNS'"],
    "raw_row": { ... }
  },
  {
    "partner_code": "COST-005",
    "company_name": "Costco Wholesale Canada",
    "reasons": ["Invalid GLN Number: 'SHORT_GLN'"],
    "raw_row": { ... }
  }
]
```

---

## 📈 Business Impact

| Metric | Before | After |
|--------|--------|-------|
| Data integrity of migrated partners | Unknown | **100% validated** |
| Partner onboarding validation time | 2–3 days manual | **< 5 minutes automated** |
| Go-live rollback risk | High | **Near zero** |

---

## 🧰 Tech Stack

- **Language:** Python 3.8+
- **Libraries:** `csv` (stdlib), `sqlite3` (stdlib), `re` (stdlib), `json` (stdlib)
- **Validation:** Python Regular Expressions (Regex)
- **Database:** SQLite (normalized B2B gateway schema)
- **Output:** HTML Report + JSON Quarantine Log

---

## 🔗 Back to Portfolio Root

[← Return to EDI Transformation Portfolio](../README.md)
