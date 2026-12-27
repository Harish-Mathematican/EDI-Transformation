import os
import sqlite3

def create_project1_data():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(base_dir, "data")
    os.makedirs(data_dir, exist_ok=True)

    # 1. Generate sample EDI 850 (Purchase Order)
    edi_850_content = (
        "ISA*00*          *00*          *ZZ*NORTHSHOP_BUYER*ZZ*CEDARBAY_BEV   *260809*1145*U*00401*000000001*0*P*>~\n"
        "GS*PO*NORTHSHOP_BUYER*CEDARBAY_BEV*20260809*1145*1*X*004010~\n"
        "ST*850*0001~\n"
        "BEG*00*SA*PO-2026-9901**20260809~\n"
        "REF*IA*CEDARBAY-CUST-8842~\n"
        "DTM*002*20260815~\n"
        "N1*ST*Northshop London Distribution Hub*92*DEPOT-501~\n"
        "PO1*1*120*CA*45.50*PE*UI*006200001234*VN*CB-LAGER-500ML~\n"
        "PO1*2*80*CA*52.00*PE*UI*006200005678*VN*CB-PILSNER-330ML~\n"
        "PO1*3*50*CA*42.00*PE*UI*006200009999*VN*CB-GOLD-ALE-473ML~\n"
        "CTT*3*250~\n"
        "SE*11*0001~\n"
        "GE*1*1~\n"
        "IEA*1*000000001~\n"
    )
    with open(os.path.join(data_dir, "sample_edi_850.edi"), "w", encoding="utf-8") as f:
        f.write(edi_850_content)

    # 2. Generate sample EDI 856 (Advance Shipping Notice - ASN)
    edi_856_content = (
        "ISA*00*          *00*          *ZZ*CEDARBAY_BEV   *ZZ*NORTHSHOP_BUYER*260809*1400*U*00401*000000002*0*P*>~\n"
        "GS*SH*CEDARBAY_BEV*NORTHSHOP_BUYER*20260809*1400*2*X*004010~\n"
        "ST*856*0001~\n"
        "BSN*00*ASN-2026-8812*20260809*1400*0001~\n"
        "DTM*011*20260810~\n"
        "HL*1**S~\n"
        "TD5**2*FHTP*M*CEDAR BAY FLEET~\n"
        "REF*CN*BOL-992812~\n"
        "HL*2*1*O~\n"
        "PRF*PO-2026-9901~\n"
        "HL*3*2*I~\n"
        "LIN*1*UI*006200001234*VN*CB-LAGER-500ML~\n"
        "SN1**120*CA~\n"
        "HL*4*2*I~\n"
        "LIN*2*UI*006200005678*VN*CB-PILSNER-330ML~\n"
        "SN1**75*CA~\n"  # Mismatch: Order was 80, ASN is 75
        "HL*5*2*I~\n"
        "LIN*3*UI*006200009999*VN*CB-GOLD-ALE-473ML~\n"
        "SN1**50*CA~\n"
        "SE*18*0001~\n"
        "GE*1*2~\n"
        "IEA*1*000000002~\n"
    )
    with open(os.path.join(data_dir, "sample_edi_856.edi"), "w", encoding="utf-8") as f:
        f.write(edi_856_content)

    # 3. Create SQLite Database simulating SAP Staging Tables
    db_path = os.path.join(data_dir, "sap_staging.db")
    if os.path.exists(db_path):
        os.remove(db_path)

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Tables
    cursor.execute("""
    CREATE TABLE sap_purchase_orders (
        po_number TEXT PRIMARY KEY,
        customer_id TEXT,
        customer_name TEXT,
        order_date TEXT,
        delivery_depot TEXT,
        total_cases INTEGER,
        status TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE sap_po_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        po_number TEXT,
        line_number INTEGER,
        upc_gtin TEXT,
        material_sku TEXT,
        ordered_qty INTEGER,
        unit_price REAL,
        FOREIGN KEY (po_number) REFERENCES sap_purchase_orders(po_number)
    )
    """)

    cursor.execute("""
    CREATE TABLE sap_shipments (
        asn_number TEXT PRIMARY KEY,
        po_number TEXT,
        ship_date TEXT,
        carrier TEXT,
        bol_number TEXT,
        status TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE sap_shipment_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        asn_number TEXT,
        upc_gtin TEXT,
        material_sku TEXT,
        shipped_qty INTEGER
    )
    """)

    # Populate SAP staging data
    cursor.execute("INSERT INTO sap_purchase_orders VALUES ('PO-2026-9901', 'CEDARBAY-CUST-8842', 'Northshop London Depot', '2026-08-09', 'DEPOT-501', 250, 'PROCESSING')")
    
    cursor.executemany("INSERT INTO sap_po_items (po_number, line_number, upc_gtin, material_sku, ordered_qty, unit_price) VALUES (?, ?, ?, ?, ?, ?)", [
        ('PO-2026-9901', 1, '006200001234', 'CB-LAGER-500ML', 120, 45.50),
        ('PO-2026-9901', 2, '006200005678', 'CB-PILSNER-330ML', 80, 52.00),
        ('PO-2026-9901', 3, '006200009999', 'CB-GOLD-ALE-473ML', 50, 42.00),
    ])

    cursor.execute("INSERT INTO sap_shipments VALUES ('ASN-2026-8812', 'PO-2026-9901', '2026-08-10', 'CEDAR BAY FLEET', 'BOL-992812', 'DISPATCHED')")

    cursor.executemany("INSERT INTO sap_shipment_items (asn_number, upc_gtin, material_sku, shipped_qty) VALUES (?, ?, ?, ?)", [
        ('ASN-2026-8812', '006200001234', 'CB-LAGER-500ML', 120),
        ('ASN-2026-8812', '006200005678', 'CB-PILSNER-330ML', 75),  # 75 shipped vs 80 ordered
        ('ASN-2026-8812', '006200009999', 'CB-GOLD-ALE-473ML', 50),
    ])

    conn.commit()
    conn.close()
    print(f"Sample EDI files and SQLite database created in {data_dir}")

if __name__ == "__main__":
    create_project1_data()
