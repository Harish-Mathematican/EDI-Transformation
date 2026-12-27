import os
import csv
import sqlite3
import json
import re
from typing import Dict, List, Tuple, Any

class PartnerMigrationETL:
    def __init__(self, target_db_path: str):
        self.target_db_path = target_db_path
        self._init_target_db()

    def _init_target_db(self):
        """Initializes normalized target B2B Gateway schema."""
        conn = sqlite3.connect(self.target_db_path)
        cursor = conn.cursor()

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS b2b_trading_partners (
            partner_id TEXT PRIMARY KEY,
            company_name TEXT,
            duns_number TEXT,
            gln_number TEXT,
            comm_protocol TEXT,
            as2_id TEXT,
            endpoint_url TEXT,
            contact_email TEXT,
            migration_status TEXT,
            onboarded_timestamp TEXT
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS partner_document_maps (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            partner_id TEXT,
            document_type TEXT,
            is_active INTEGER,
            FOREIGN KEY (partner_id) REFERENCES b2b_trading_partners(partner_id)
        )
        """)

        conn.commit()
        conn.close()

    def validate_duns(self, duns: str) -> bool:
        """Validates 9-digit DUNS number format."""
        return bool(re.match(r"^\d{9}$", duns.strip()))

    def validate_gln(self, gln: str) -> bool:
        """Validates 13-digit GLN number format."""
        return bool(re.match(r"^\d{13}$", gln.strip()))

    def process_migration(self, csv_file_path: str) -> Tuple[int, int, str, str]:
        """Runs Extract, Transform, Load (ETL) pipeline."""
        valid_count = 0
        quarantine_records = []

        conn = sqlite3.connect(self.target_db_path)
        cursor = conn.cursor()

        with open(csv_file_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                p_code = row["partner_code"].strip()
                company = row["company_name"].strip()
                duns = row["duns_number"].strip()
                gln = row["gln_number"].strip()
                protocol = row["comm_protocol"].strip().upper()
                as2_id = row["as2_id"].strip()
                endpoint = row["endpoint_url"].strip()
                docs = [d.strip() for d in row["supported_docs"].split(",") if d.strip()]
                email = row["contact_email"].strip()

                reasons = []
                if not self.validate_duns(duns):
                    reasons.append(f"Invalid DUNS Number: '{duns}'")
                if not self.validate_gln(gln):
                    reasons.append(f"Invalid GLN Number: '{gln}'")

                if reasons:
                    quarantine_records.append({
                        "partner_code": p_code,
                        "company_name": company,
                        "reasons": reasons,
                        "raw_row": row
                    })
                    continue

                # Load into target normalized database
                cursor.execute("""
                INSERT OR REPLACE INTO b2b_trading_partners 
                (partner_id, company_name, duns_number, gln_number, comm_protocol, as2_id, endpoint_url, contact_email, migration_status, onboarded_timestamp)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'READY_FOR_GO_LIVE', datetime('now'))
                """, (p_code, company, duns, gln, protocol, as2_id, endpoint, email))

                # Delete existing doc maps if any
                cursor.execute("DELETE FROM partner_document_maps WHERE partner_id = ?", (p_code,))
                for doc in docs:
                    cursor.execute("""
                    INSERT INTO partner_document_maps (partner_id, document_type, is_active)
                    VALUES (?, ?, 1)
                    """, (p_code, doc))

                valid_count += 1

        conn.commit()
        conn.close()

        base_dir = os.path.dirname(csv_file_path)
        quarantine_path = os.path.join(base_dir, "migration_quarantine.json")
        with open(quarantine_path, "w", encoding="utf-8") as f:
            json.dump(quarantine_records, f, indent=2)

        return valid_count, len(quarantine_records), quarantine_path, self.target_db_path

    def generate_migration_report(self, valid_cnt: int, quarentine_cnt: int, output_path: str):
        """Generates HTML Migration Readiness Report."""
        conn = sqlite3.connect(self.target_db_path)
        cursor = conn.cursor()

        cursor.execute("""
        SELECT p.partner_id, p.company_name, p.comm_protocol, p.duns_number, COUNT(d.id) as doc_count
        FROM b2b_trading_partners p
        LEFT JOIN partner_document_maps d ON p.partner_id = d.partner_id
        GROUP BY p.partner_id
        """)
        rows = cursor.fetchall()
        conn.close()

        table_rows = ""
        for r in rows:
            table_rows += f"""
            <tr>
                <td><strong>{r[0]}</strong></td>
                <td>{r[1]}</td>
                <td><code>{r[2]}</code></td>
                <td>{r[3]}</td>
                <td><span style="background-color: #28a745; color: white; padding: 4px 8px; border-radius: 4px;">{r[4]} Docs Mapped</span></td>
            </tr>
            """

        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Cedar Bay B2B Partner Migration Readiness Report</title>
            <style>
                body {{ font-family: 'Segoe UI', Arial, sans-serif; background-color: #f8f9fa; color: #333; margin: 0; padding: 30px; }}
                .header {{ background: linear-gradient(135deg, #0f2027 0%, #203a43 50%, #2c5364 100%); color: white; padding: 25px; border-radius: 8px; }}
                .card {{ background: white; border-radius: 8px; padding: 20px; margin-top: 20px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }}
                .summary {{ display: flex; gap: 20px; margin-top: 15px; }}
                .box {{ flex: 1; background: #e9ecef; padding: 15px; border-radius: 6px; text-align: center; }}
                .box .num {{ font-size: 28px; font-weight: bold; margin-top: 5px; }}
                table {{ width: 100%; border-collapse: collapse; margin-top: 15px; }}
                th, td {{ padding: 12px 15px; text-align: left; border-bottom: 1px solid #e9ecef; }}
                th {{ background-color: #f1f3f5; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1 style="margin:0;">Cedar Bay Beverages — B2B Gateway Partner Migration Audit</h1>
                <p style="margin:5px 0 0 0; opacity:0.9;">ETL Pipeline & Schema Normalization Summary</p>
            </div>
            <div class="card">
                <h2>Migration Readiness Overview</h2>
                <div class="summary">
                    <div class="box">
                        <div>Successfully Migrated Partners</div>
                        <div class="num" style="color: #28a745;">{valid_cnt}</div>
                    </div>
                    <div class="box">
                        <div>Quarantined Partner Records</div>
                        <div class="num" style="color: #dc3545;">{quarentine_cnt}</div>
                    </div>
                </div>
                <h3>Active Migrated B2B Gateway Accounts</h3>
                <table>
                    <thead>
                        <tr>
                            <th>Partner Code</th>
                            <th>Company Name</th>
                            <th>Protocol</th>
                            <th>DUNS Number</th>
                            <th>Mapping Status</th>
                        </tr>
                    </thead>
                    <tbody>
                        {table_rows}
                    </tbody>
                </table>
            </div>
        </body>
        </html>
        """

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html_content)
        print(f"HTML Migration Report generated at {output_path}")

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))
    csv_file = os.path.join(base_dir, "data", "legacy_partners.csv")
    target_db = os.path.join(base_dir, "data", "b2b_gateway_schema.db")
    report_file = os.path.join(base_dir, "partner_migration_report.html")

    etl = PartnerMigrationETL(target_db)
    valid_cnt, quarantine_cnt, q_path, db_p = etl.process_migration(csv_file)
    print(f"ETL Complete: {valid_cnt} partners migrated, {quarantine_cnt} quarantined.")

    etl.generate_migration_report(valid_cnt, quarantine_cnt, report_file)
