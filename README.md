# EDI projects: orders, errors and partner data

[![Checks](https://github.com/Harish-Mathematican/EDI-Transformation/actions/workflows/checks.yml/badge.svg)](https://github.com/Harish-Mathematican/EDI-Transformation/actions/workflows/checks.yml)

Companies send each other orders and shipping notices as EDI files. When a file and the business system disagree, trucks wait and customers get the wrong amount. These four small Python and SQL projects show how to find those problems.

> **This is a personal practice project.** Cedar Bay Beverages is an invented company. All customers, products, prices and records are made up.

| Project | What it does | Try this file |
|---|---|---|
| [1. Order check](project1/) | Reads an order (EDI 850) and a shipping notice (EDI 856), compares them with a database, and reports differences | `edi_validator.py` |
| [2. Error monitor](project2/) | Counts failed messages, measures how long fixes take, and lists the urgent ones | `edi_monitor.py` |
| [3. Partner data move](project3/) | Checks old partner records, loads the good ones, and sets the bad ones aside with a reason | `partner_migration_etl.py` |
| [4. Sales and EDI analysis](project4/) | Explores a year of made-up orders, shipments and stock in a notebook | `sales_and_edi_analysis.ipynb` |

## Run it on Linux

Projects 1 to 3 need only Python 3.8 or newer.

```bash
git clone https://github.com/Harish-Mathematican/EDI-Transformation.git
cd EDI-Transformation
bash run_all.sh
```

Then open the reports, for example `xdg-open project1/reconciliation_report.html`.

On macOS use `open` instead of `xdg-open`. On Windows, run the commands inside `run_all.sh` one at a time with `python`.

For the project 4 notebook:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r project4/requirements.txt
cd project4/source-code
jupyter notebook sales_and_edi_analysis.ipynb
```

## What you should see

- **Project 1** finds one planted problem: 80 cases were ordered but 75 were shipped.
- **Project 2** uses random sample errors, so its numbers change on each run.
- **Project 3** loads 5 partners and sets 2 aside: one has a bad DUNS number and one has a bad location number.

## Checks

```bash
python3 -m unittest discover tests -v
```

## Limits

- The EDI reader handles these sample files, not every form of the X12 standard.
- SQLite stands in for a business system such as SAP. Nothing connects to a real one.

## License

[MIT](LICENSE)
