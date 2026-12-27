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
        ["NSHP-001", "Northshop Retail & Distribution", "123456789", "0062000000014", "AS2", "NORTHSHOP_AS2", "https://as2.northshop.example/receive", "850,855,856,810", "edi@northshop.example"],
        ["CASK-002", "Cork & Cask Canada", "987654321", "0062000000021", "AS2", "CORKCASK_AS2", "https://edi.corkandcask.example/as2", "850,856,810,852", "b2b@corkandcask.example"],
        ["GBSK-003", "Green Basket Inc", "456789123", "0062000000038", "SFTP", "N/A", "sftp://sftp.greenbasket.example:22/edi_in", "850,810", "supply@greenbasket.example"],
        ["CITY-004", "City Foods Ontario Inc", "INVALID_DUNS", "0062000000045", "AS2", "CITYFOODS_AS2", "https://as2.cityfoods.example", "850,856", "edi@cityfoods.example"], # Invalid DUNS
        ["BULK-005", "Bulk Club Canada", "789123456", "SHORT_GLN", "AS2", "BULKCLUB_AS2", "https://edi.bulkclub.example", "850,855,856,810,852", "b2b@bulkclub.example"], # Invalid GLN
        ["VALU-006", "Value Mart Corp", "321654987", "0062000000069", "AS2", "VALUEMART_AS2", "https://as2.valuemart.example", "850,855,856,810", "edi@valuemart.example"],
        ["FGRO-007", "Family Grocer Inc", "654987321", "0062000000076", "FTPS", "N/A", "ftps://ftps.familygrocer.example:990", "850,810", "b2b@familygrocer.example"],
    ]

    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)

    print(f"Project 3 raw legacy CSV data generated at {csv_path}")

if __name__ == "__main__":
    create_project3_data()
