#!/usr/bin/env bash
# Runs projects 1 to 3 and writes their HTML reports.
set -euo pipefail
cd "$(dirname "$0")"

(cd project1 && python3 generate_sample_data.py && python3 edi_validator.py)
(cd project2 && python3 generate_log_data.py && python3 edi_monitor.py)
(cd project3 && python3 generate_legacy_data.py && python3 partner_migration_etl.py)

echo
echo "Reports:"
ls project1/reconciliation_report.html project2/edi_operations_dashboard.html project3/partner_migration_report.html
