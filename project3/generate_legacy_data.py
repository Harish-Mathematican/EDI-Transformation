import os
import csv

def create_project3_data():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(base_dir, "data")
    os.makedirs(data_dir, exist_ok=True)

    csv_path = os.path.join(data_dir, "legacy_partners.csv")

    # Messy raw legacy partner data (simulating legacy EDI database export)
    headers = [
        "partner_code", "company_name", "duns_number", "gln_number",
        "comm_protocol", "as2_id", "endpoint_url", "supported_docs", "contact_email"
    ]

    rows = [
        ["LCBO-001", "LCBO Retail & Distribution", "123456789", "0062000000014", "AS2", "LCBO_AS2_PROD", "https://as2.lcbo.com/receive", "850,855,856,810", "edi.support@lcbo.ca"],
        ["TBS-002", "The Beer Store Canada", "987654321", "0062000000021", "AS2", "TBS_AS2_PROD", "https://edi.thebeerstore.ca/as2", "850,856,810,852", "b2b@thebeerstore.ca"],
        ["LOB-003", "Loblaws Companies Inc", "456789123", "0062000000038", "SFTP", "N/A", "sftp://sftp.loblaws.ca:22/edi_in", "850,810", "supplychain@loblaws.ca"],
        ["MET-004", "Metro Ontario Inc", "INVALID_DUNS", "0062000000045", "AS2", "METRO_AS2", "https://as2.metro.ca", "850,856", "edi@metro.ca"], # Invalid DUNS
        ["COST-005", "Costco Wholesale Canada", "789123456", "SHORT_GLN", "AS2", "COSTCO_AS2", "https://edi.costco.com", "850,855,856,810,852", "b2bops@costco.com"], # Invalid GLN
        ["WAL-006", "Walmart Canada Corp", "321654987", "0062000000069", "AS2", "WALMART_AS2", "https://as2.walmart.ca", "850,855,856,810", "edi@walmart.ca"],
        ["SOB-007", "Sobeys Capital Inc", "654987321", "0062000000076", "FTPS", "N/A", "ftps://ftps.sobeys.com:990", "850,810", "b2b.support@sobeys.com"],
    ]

    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)

    print(f"Project 3 raw legacy CSV data generated at {csv_path}")

if __name__ == "__main__":
    create_project3_data()
