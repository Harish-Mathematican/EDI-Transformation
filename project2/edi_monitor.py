import os
import sqlite3
import csv
from typing import Dict, List, Any

class EDIMonitoringEngine:
    def __init__(self, db_path: str):
        self.db_path = db_path

    def get_kpi_summary(self) -> Dict[str, Any]:
        """Calculates core KPI metrics from SQLite error logs."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Total open errors
        cursor.execute("SELECT COUNT(*) FROM edi_error_logs WHERE status IN ('OPEN', 'IN_PROGRESS')")
        total_open = cursor.fetchone()[0]

        # Total resolved errors
        cursor.execute("SELECT COUNT(*) FROM edi_error_logs WHERE status = 'RESOLVED'")
        total_resolved = cursor.fetchone()[0]

        # Average MTTR (Mean Time to Resolution)
        cursor.execute("SELECT AVG(mttr_minutes) FROM edi_error_logs WHERE status = 'RESOLVED'")
        avg_mttr = round(cursor.fetchone()[0] or 0, 1)

        # High priority error count (e.g. ASN / SAP IDoc failures)
        cursor.execute("SELECT COUNT(*) FROM edi_error_logs WHERE status != 'RESOLVED' AND error_category IN ('MISSING_SSCC18_BARCODE', 'SAP_IDOC_STATUS_51')")
        critical_open = cursor.fetchone()[0]

        conn.close()
        return {
            "total_open": total_open,
            "total_resolved": total_resolved,
            "avg_mttr_minutes": avg_mttr,
            "critical_open": critical_open
        }

    def get_partner_breakdown(self) -> List[Dict[str, Any]]:
        """Queries partner error breakdown and evaluates against SLAs."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        query = """
        SELECT 
            e.trading_partner,
            s.partner_name,
            COUNT(e.log_id) as total_errors,
            SUM(CASE WHEN e.status != 'RESOLVED' THEN 1 ELSE 0 END) as open_errors,
            ROUND(AVG(CASE WHEN e.status = 'RESOLVED' THEN e.mttr_minutes END), 1) as avg_mttr,
            s.max_allowed_mttr_minutes as sla_limit
        FROM edi_error_logs e
        JOIN partner_slas s ON e.trading_partner = s.partner_id
        GROUP BY e.trading_partner
        ORDER BY open_errors DESC
        """

        cursor.execute(query)
        rows = cursor.fetchall()
        conn.close()

        result = []
        for r in rows:
            avg_mttr = r[4] or 0
            sla_breached = avg_mttr > r[5]
            result.append({
                "partner_id": r[0],
                "partner_name": r[1],
                "total_errors": r[2],
                "open_errors": r[3],
                "avg_mttr": avg_mttr,
                "sla_limit": r[5],
                "sla_breached": sla_breached
            })
        return result

    def export_critical_alerts_csv(self, output_path: str):
        """Exports open high-priority EDI exceptions to CSV for operational team follow-up."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        query = """
        SELECT transaction_id, trading_partner, document_type, error_category, error_description, created_timestamp
        FROM edi_error_logs
        WHERE status IN ('OPEN', 'IN_PROGRESS')
        ORDER BY created_timestamp ASC
        """
        cursor.execute(query)
        rows = cursor.fetchall()
        conn.close()

        with open(output_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Transaction ID", "Partner", "Document Type", "Error Category", "Description", "Created Timestamp"])
            writer.writerows(rows)

        print(f"Exported {len(rows)} critical alert records to {output_path}")

    def generate_dashboard_html(self, output_path: str):
        """Generates Executive Dashboard HTML."""
        kpis = self.get_kpi_summary()
        partners = self.get_partner_breakdown()

        partner_rows = ""
        for p in partners:
            badge = '<span style="background-color: #dc3545; color: white; padding: 4px 8px; border-radius: 4px;">SLA BREACH RISK</span>' if p["sla_breached"] else '<span style="background-color: #28a745; color: white; padding: 4px 8px; border-radius: 4px;">WITHIN SLA</span>'
            partner_rows += f"""
            <tr>
                <td><strong>{p['partner_name']}</strong> ({p['partner_id']})</td>
                <td>{p['total_errors']}</td>
                <td><strong style="color: #dc3545;">{p['open_errors']}</strong></td>
                <td>{p['avg_mttr']} mins (Max: {p['sla_limit']} mins)</td>
                <td>{badge}</td>
            </tr>
            """

        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Cedar Bay EDI Operations & Exception Monitoring Dashboard</title>
            <style>
                body {{ font-family: 'Segoe UI', Arial, sans-serif; background-color: #f4f6f9; color: #333; margin: 0; padding: 30px; }}
                .header {{ background: #1a2a3a; color: white; padding: 25px; border-radius: 8px; }}
                .kpi-grid {{ display: flex; gap: 20px; margin-top: 20px; }}
                .kpi-card {{ flex: 1; background: white; border-radius: 8px; padding: 20px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); text-align: center; }}
                .kpi-card h3 {{ margin: 0; color: #6c757d; font-size: 14px; text-transform: uppercase; }}
                .kpi-card .number {{ font-size: 32px; font-weight: bold; margin-top: 10px; color: #1a2a3a; }}
                .card {{ background: white; border-radius: 8px; padding: 20px; margin-top: 25px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }}
                table {{ width: 100%; border-collapse: collapse; margin-top: 15px; }}
                th, td {{ padding: 12px 15px; text-align: left; border-bottom: 1px solid #e9ecef; }}
                th {{ background-color: #e9ecef; color: #495057; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1 style="margin:0;">Cedar Bay Beverages — EDI Exception Monitoring Dashboard</h1>
                <p style="margin:5px 0 0 0; opacity:0.8;">Real-Time Operational Audit & SLA Breach Alert System</p>
            </div>

            <div class="kpi-grid">
                <div class="kpi-card">
                    <h3>Active Open Exceptions</h3>
                    <div class="number" style="color: #dc3545;">{kpis['total_open']}</div>
                </div>
                <div class="kpi-card">
                    <h3>Resolved Incidents</h3>
                    <div class="number" style="color: #28a745;">{kpis['total_resolved']}</div>
                </div>
                <div class="kpi-card">
                    <h3>Average MTTR</h3>
                    <div class="number">{kpis['avg_mttr_minutes']} <span style="font-size:16px;">mins</span></div>
                </div>
                <div class="kpi-card">
                    <h3>Critical ASN/IDoc Blockers</h3>
                    <div class="number" style="color: #fd7e14;">{kpis['critical_open']}</div>
                </div>
            </div>

            <div class="card">
                <h2>Trading Partner SLA & Performance Audit</h2>
                <table>
                    <thead>
                        <tr>
                            <th>Partner Name</th>
                            <th>Total Incidents</th>
                            <th>Open Exceptions</th>
                            <th>Average MTTR</th>
                            <th>SLA Status</th>
                        </tr>
                    </thead>
                    <tbody>
                        {partner_rows}
                    </tbody>
                </table>
            </div>
        </body>
        </html>
        """

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html_content)
        print(f"Executive Dashboard HTML generated at {output_path}")

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))
    db_path = os.path.join(base_dir, "data", "edi_transaction_logs.db")
    dashboard_path = os.path.join(base_dir, "edi_operations_dashboard.html")
    csv_alert_path = os.path.join(base_dir, "critical_open_exceptions.csv")

    monitor = EDIMonitoringEngine(db_path)
    monitor.export_critical_alerts_csv(csv_alert_path)
    monitor.generate_dashboard_html(dashboard_path)
