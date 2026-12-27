import os
import sqlite3
import json
from dataclasses import dataclass, asdict
from typing import List, Dict, Any

@dataclass
class EDI850LineItem:
    line_number: int
    quantity: int
    unit_price: float
    upc_gtin: str
    material_sku: str

@dataclass
class EDI850Parsed:
    po_number: str
    customer_ref: str
    order_date: str
    delivery_depot: str
    items: List[EDI850LineItem]

@dataclass
class ReconciliationDiscrepancy:
    po_number: str
    line_number: int
    upc_gtin: str
    material_sku: str
    issue_type: str  # e.g., 'QTY_MISMATCH', 'PRICE_MISMATCH', 'MISSING_SKU'
    edi_value: Any
    sap_value: Any
    severity: str  # 'HIGH', 'MEDIUM', 'LOW'
    action_required: str

class EDIValidatorEngine:
    def __init__(self, db_path: str):
        self.db_path = db_path

    def parse_x12_850(self, file_path: str) -> EDI850Parsed:
        """Parses raw ANSI X12 EDI 850 string into structured dataclass."""
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()

        segments = [s.strip() for s in content.replace("\n", "").split("~") if s.strip()]
        
        po_number = ""
        customer_ref = ""
        order_date = ""
        delivery_depot = ""
        items = []

        for seg in segments:
            fields = seg.split("*")
            seg_id = fields[0]

            if seg_id == "BEG":
                po_number = fields[3]
                order_date = fields[5]
            elif seg_id == "REF" and len(fields) > 2 and fields[1] == "IA":
                customer_ref = fields[2]
            elif seg_id == "N1" and len(fields) > 4 and fields[1] == "ST":
                delivery_depot = fields[4]
            elif seg_id == "PO1":
                line_no = int(fields[1])
                qty = int(fields[2])
                price = float(fields[4])
                upc = fields[7] if len(fields) > 7 else ""
                sku = fields[9] if len(fields) > 9 else ""
                items.append(EDI850LineItem(
                    line_number=line_no,
                    quantity=qty,
                    unit_price=price,
                    upc_gtin=upc,
                    material_sku=sku
                ))

        return EDI850Parsed(
            po_number=po_number,
            customer_ref=customer_ref,
            order_date=order_date,
            delivery_depot=delivery_depot,
            items=items
        )

    def reconcile_850_with_sap(self, parsed_850: EDI850Parsed) -> List[ReconciliationDiscrepancy]:
        """Compares parsed EDI 850 against SAP staging tables in SQLite."""
        discrepancies = []
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Check if PO exists in SAP
        cursor.execute("SELECT po_number, status FROM sap_purchase_orders WHERE po_number = ?", (parsed_850.po_number,))
        po_row = cursor.fetchone()

        if not po_row:
            discrepancies.append(ReconciliationDiscrepancy(
                po_number=parsed_850.po_number,
                line_number=0,
                upc_gtin="N/A",
                material_sku="N/A",
                issue_type="HEADER_NOT_FOUND",
                edi_value=parsed_850.po_number,
                sap_value="MISSING",
                severity="HIGH",
                action_required="Ingest PO into SAP Order Staging Table"
            ))
            conn.close()
            return discrepancies

        # Compare line items
        cursor.execute("SELECT line_number, upc_gtin, material_sku, ordered_qty, unit_price FROM sap_po_items WHERE po_number = ?", (parsed_850.po_number,))
        sap_items = {row[0]: row for row in cursor.fetchall()}

        for edi_item in parsed_850.items:
            sap_item = sap_items.get(edi_item.line_number)
            if not sap_item:
                discrepancies.append(ReconciliationDiscrepancy(
                    po_number=parsed_850.po_number,
                    line_number=edi_item.line_number,
                    upc_gtin=edi_item.upc_gtin,
                    material_sku=edi_item.material_sku,
                    issue_type="EXTRA_EDI_LINE",
                    edi_value=edi_item.quantity,
                    sap_value="MISSING",
                    severity="HIGH",
                    action_required="Review PO line additions with commercial buyer"
                ))
                continue

            sap_line, sap_upc, sap_sku, sap_qty, sap_price = sap_item

            # Check quantity
            if edi_item.quantity != sap_qty:
                discrepancies.append(ReconciliationDiscrepancy(
                    po_number=parsed_850.po_number,
                    line_number=edi_item.line_number,
                    upc_gtin=edi_item.upc_gtin,
                    material_sku=edi_item.material_sku,
                    issue_type="QTY_MISMATCH",
                    edi_value=edi_item.quantity,
                    sap_value=sap_qty,
                    severity="MEDIUM",
                    action_required="Verify case order quantities with customer purchasing"
                ))

            # Check price
            if abs(edi_item.unit_price - sap_price) > 0.01:
                discrepancies.append(ReconciliationDiscrepancy(
                    po_number=parsed_850.po_number,
                    line_number=edi_item.line_number,
                    upc_gtin=edi_item.upc_gtin,
                    material_sku=edi_item.material_sku,
                    issue_type="PRICE_MISMATCH",
                    edi_value=edi_item.unit_price,
                    sap_value=sap_price,
                    severity="HIGH",
                    action_required="Update pricing condition records in SAP SD"
                ))

        conn.close()
        return discrepancies

    def reconcile_856_asn_with_sap(self, asn_file_path: str) -> List[ReconciliationDiscrepancy]:
        """Parses EDI 856 ASN and reconciles against SAP shipment records."""
        with open(asn_file_path, "r", encoding="utf-8") as f:
            content = f.read()

        segments = [s.strip() for s in content.replace("\n", "").split("~") if s.strip()]
        
        asn_number = ""
        po_number = ""
        asn_items = []

        current_sku = ""
        current_upc = ""

        for seg in segments:
            fields = seg.split("*")
            if fields[0] == "BSN":
                asn_number = fields[2]
            elif fields[0] == "PRF":
                po_number = fields[1]
            elif fields[0] == "LIN":
                current_upc = fields[3] if len(fields) > 3 else ""
                current_sku = fields[5] if len(fields) > 5 else ""
            elif fields[0] == "SN1":
                qty = int(fields[2])
                asn_items.append({
                    "upc": current_upc,
                    "sku": current_sku,
                    "shipped_qty": qty
                })

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Fetch SAP shipment details
        cursor.execute("SELECT upc_gtin, material_sku, shipped_qty FROM sap_shipment_items WHERE asn_number = ?", (asn_number,))
        sap_shipment = {row[0]: row[2] for row in cursor.fetchall()}

        # Fetch SAP PO ordered details to check partial shipments
        cursor.execute("SELECT upc_gtin, ordered_qty FROM sap_po_items WHERE po_number = ?", (po_number,))
        sap_po_ordered = {row[0]: row[1] for row in cursor.fetchall()}

        discrepancies = []

        for item in asn_items:
            upc = item["upc"]
            shipped = item["shipped_qty"]
            ordered = sap_po_ordered.get(upc, 0)

            if shipped != ordered:
                discrepancies.append(ReconciliationDiscrepancy(
                    po_number=po_number,
                    line_number=0,
                    upc_gtin=upc,
                    material_sku=item["sku"],
                    issue_type="PARTIAL_SHIPMENT_ASN",
                    edi_value=shipped,
                    sap_value=ordered,
                    severity="MEDIUM",
                    action_required=f"Notify customer of short-shipment: {ordered - shipped} cases short"
                ))

        conn.close()
        return discrepancies

    def generate_html_report(self, discrepancies: List[ReconciliationDiscrepancy], output_path: str):
        """Generates a professional HTML Audit Report for Cedar Bay EDI Stakeholders."""
        rows_html = ""
        for d in discrepancies:
            badge_color = "#dc3545" if d.severity == "HIGH" else "#ffc107" if d.severity == "MEDIUM" else "#17a2b8"
            rows_html += f"""
            <tr>
                <td><strong>{d.po_number}</strong></td>
                <td>{d.upc_gtin} ({d.material_sku})</td>
                <td><span style="background-color: {badge_color}; color: white; padding: 4px 8px; border-radius: 4px; font-size: 12px; font-weight: bold;">{d.issue_type}</span></td>
                <td>EDI Payload: <code>{d.edi_value}</code></td>
                <td>SAP Staging: <code>{d.sap_value}</code></td>
                <td>{d.action_required}</td>
            </tr>
            """

        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Cedar Bay Beverages EDI Reconciliation Audit Report</title>
            <style>
                body {{ font-family: 'Segoe UI', Arial, sans-serif; background-color: #f8f9fa; color: #333; margin: 0; padding: 30px; }}
                .header {{ background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%); color: white; padding: 25px; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }}
                .header h1 {{ margin: 0; font-size: 24px; }}
                .header p {{ margin: 5px 0 0 0; opacity: 0.9; }}
                .card {{ background: white; border-radius: 8px; padding: 20px; margin-top: 20px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }}
                table {{ width: 100%; border-collapse: collapse; margin-top: 15px; }}
                th, td {{ padding: 12px 15px; text-align: left; border-bottom: 1px solid #e9ecef; }}
                th {{ background-color: #f1f3f5; color: #495057; font-weight: 600; }}
                tr:hover {{ background-color: #f8f9fa; }}
                code {{ background: #e9ecef; padding: 2px 6px; border-radius: 4px; font-family: monospace; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>Cedar Bay Beverages — EDI Payload Reconciliation Audit</h1>
                <p>Automated B2B Order-to-Cash (O2C) Validation & Exception Report</p>
            </div>
            <div class="card">
                <h2>Reconciliation Summary</h2>
                <p>Total Discrepancies Flagged: <strong>{len(discrepancies)}</strong></p>
                <table>
                    <thead>
                        <tr>
                            <th>PO / Reference</th>
                            <th>Item / SKU</th>
                            <th>Issue Type</th>
                            <th>EDI Payload</th>
                            <th>SAP Record</th>
                            <th>Action Required</th>
                        </tr>
                    </thead>
                    <tbody>
                        {rows_html}
                    </tbody>
                </table>
            </div>
        </body>
        </html>
        """

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html_content)
        print(f"HTML Reconciliation Report saved to {output_path}")

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))
    db_path = os.path.join(base_dir, "data", "sap_staging.db")
    edi_850_path = os.path.join(base_dir, "data", "sample_edi_850.edi")
    edi_856_path = os.path.join(base_dir, "data", "sample_edi_856.edi")
    report_path = os.path.join(base_dir, "reconciliation_report.html")

    engine = EDIValidatorEngine(db_path)
    parsed_850 = engine.parse_x12_850(edi_850_path)
    print(f"Parsed EDI 850 PO: {parsed_850.po_number} with {len(parsed_850.items)} items.")

    disc_850 = engine.reconcile_850_with_sap(parsed_850)
    disc_856 = engine.reconcile_856_asn_with_sap(edi_856_path)

    all_discrepancies = disc_850 + disc_856
    print(f"Reconciliation Complete. Found {len(all_discrepancies)} exceptions.")

    engine.generate_html_report(all_discrepancies, report_path)
