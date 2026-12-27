"""Checks that each project finds the problems planted in its sample data."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for name in ("project1", "project2", "project3"):
    sys.path.insert(0, str(ROOT / name))

from edi_monitor import EDIMonitoringEngine
from edi_validator import EDIValidatorEngine
from generate_legacy_data import create_project3_data
from generate_log_data import create_project2_data
from generate_sample_data import create_project1_data
from partner_migration_etl import PartnerMigrationETL


class ProjectTests(unittest.TestCase):
    def test_order_check_finds_the_short_shipment(self):
        create_project1_data()
        data = ROOT / "project1" / "data"
        engine = EDIValidatorEngine(str(data / "sap_staging.db"))
        order = engine.parse_x12_850(str(data / "sample_edi_850.edi"))
        self.assertEqual(len(order.items), 3)
        self.assertEqual(engine.reconcile_850_with_sap(order), [])
        problems = engine.reconcile_856_asn_with_sap(str(data / "sample_edi_856.edi"))
        self.assertEqual([p.material_sku for p in problems], ["CB-PILSNER-330ML"])

    def test_edi_header_has_the_fixed_length(self):
        create_project1_data()
        for name in ("sample_edi_850.edi", "sample_edi_856.edi"):
            header = (ROOT / "project1" / "data" / name).read_text().splitlines()[0]
            self.assertEqual(len(header), 106)

    def test_error_monitor_counts_every_record(self):
        create_project2_data()
        engine = EDIMonitoringEngine(str(ROOT / "project2" / "data" / "edi_transaction_logs.db"))
        summary = engine.get_kpi_summary()
        self.assertEqual(summary["total_open"] + summary["total_resolved"], 25)

    def test_partner_move_sets_bad_records_aside(self):
        create_project3_data()
        with tempfile.TemporaryDirectory() as folder:
            etl = PartnerMigrationETL(str(Path(folder) / "gateway.db"))
            source = ROOT / "project3" / "data" / "legacy_partners.csv"
            loaded, set_aside, *_ = etl.process_migration(str(source))
        self.assertEqual((loaded, set_aside), (5, 2))


if __name__ == "__main__":
    unittest.main()
