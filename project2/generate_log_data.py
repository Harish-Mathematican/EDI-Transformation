import os
import sqlite3
import random
from datetime import datetime, timedelta

def create_project2_data():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(base_dir, "data")
    os.makedirs(data_dir, exist_ok=True)

    db_path = os.path.join(data_dir, "edi_transaction_logs.db")
    if os.path.exists(db_path):
        os.remove(db_path)

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Create tables
    cursor.execute("""
    CREATE TABLE edi_error_logs (
        log_id INTEGER PRIMARY KEY AUTOINCREMENT,
        transaction_id TEXT,
        edi_standard TEXT,
        document_type TEXT,
        trading_partner TEXT,
        error_category TEXT,
        error_description TEXT,
        status TEXT, -- 'OPEN', 'IN_PROGRESS', 'RESOLVED'
        created_timestamp TEXT,
        resolved_timestamp TEXT,
        mttr_minutes INTEGER
    )
    """)

    cursor.execute("""
    CREATE TABLE partner_slas (
        partner_id TEXT PRIMARY KEY,
        partner_name TEXT,
        max_allowed_mttr_minutes INTEGER,
        max_error_rate_pct REAL
    )
    """)

    # Populate partner SLAs
    cursor.executemany("INSERT INTO partner_slas VALUES (?, ?, ?, ?)", [
        ('NORTHSHOP_BUYER', 'Northshop Retail & Wholesale', 60, 1.0),
        ('CORK_CASK', 'Cork & Cask', 45, 0.5),
        ('GREEN_BASKET', 'Green Basket Ltd', 90, 2.0),
        ('CITY_FOODS', 'City Foods Distribution', 120, 2.5),
    ])

    # Sample error log records
    partners = ['NORTHSHOP_BUYER', 'CORK_CASK', 'GREEN_BASKET', 'CITY_FOODS']
    doc_types = ['850_PO', '856_ASN', '810_INVOICE', '852_INVENTORY']
    error_cats = [
        'MISSING_SSCC18_BARCODE',
        'UNMAPPED_PARTNER_DUNS',
        'SAP_IDOC_STATUS_51',
        'UNIT_PRICE_DISCREPANCY',
        'AS2_CONNECTION_TIMEOUT'
    ]

    now = datetime.now()
    records = []

    # Generate 25 realistic sample error logs
    for i in range(1, 26):
        tx_id = f"TX-2026-{1000 + i}"
        partner = random.choice(partners)
        doc = random.choice(doc_types)
        cat = random.choice(error_cats)
        
        # 70% resolved, 30% open
        is_resolved = random.random() < 0.7
        status = 'RESOLVED' if is_resolved else random.choice(['OPEN', 'IN_PROGRESS'])
        
        created_dt = now - timedelta(hours=random.randint(1, 48), minutes=random.randint(0, 59))
        created_str = created_dt.strftime("%Y-%m-%d %H:%M:%S")

        if is_resolved:
            mttr = random.randint(15, 180)
            resolved_dt = created_dt + timedelta(minutes=mttr)
            resolved_str = resolved_dt.strftime("%Y-%m-%d %H:%M:%S")
        else:
            mttr = None
            resolved_str = None

        desc = f"EDI Exception on {doc} from {partner}: {cat} detected during payload validation."

        records.append((
            tx_id, 'ANSI_X12', doc, partner, cat, desc, status, created_str, resolved_str, mttr
        ))

    cursor.executemany("""
    INSERT INTO edi_error_logs (
        transaction_id, edi_standard, document_type, trading_partner,
        error_category, error_description, status, created_timestamp, resolved_timestamp, mttr_minutes
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, records)

    conn.commit()
    conn.close()
    print(f"Project 2 database populated with 25 transaction logs in {db_path}")

if __name__ == "__main__":
    create_project2_data()
