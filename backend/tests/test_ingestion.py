"""Unit and integration tests for the MPLADS data ingestion pipeline."""

import os
import sys
from datetime import date
import pytest

# Ensure project root is in sys.path
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from backend.services.ingestion import (
    clean_text,
    parse_amount,
    parse_date,
    extract_canonical_work_id,
    is_grand_total_row,
    MPLADSDataIngestionService,
)


class TestTextAndValueCleaning:
    """Test fundamental parsing functions."""

    def test_clean_text(self):
        assert clean_text("  hello   world  ") == "hello world"
        assert clean_text("hello\xa0world") == "hello world"
        assert clean_text("  \t \n ") == ""
        assert clean_text(None) == ""

    def test_parse_amount_valid(self):
        amt, err = parse_amount("497185")
        assert amt == 497185.0
        assert err is None

        amt, err = parse_amount("₹ 4,05,67,400.50")
        assert amt == 40567400.50
        assert err is None

        amt, err = parse_amount("1,90,289,442")
        assert amt == 190289442.0
        assert err is None

    def test_parse_amount_invalid(self):
        amt, err = parse_amount("N/A")
        assert amt is None
        assert err is not None

        amt, err = parse_amount("")
        assert amt is None
        assert err is not None

        amt, err = parse_amount(None)
        assert amt is None
        assert err is not None

    def test_parse_date_valid(self):
        d, err = parse_date("08-Jul-2024")
        assert d == date(2024, 7, 8)
        assert err is None

        d, err = parse_date("04-Sep-2026")
        assert d == date(2026, 9, 4)
        assert err is None

        d, err = parse_date("2025-10-15")
        assert d == date(2025, 10, 15)
        assert err is None

    def test_parse_date_invalid(self):
        d, err = parse_date("invalid-date")
        assert d is None
        assert err is not None

        d, err = parse_date("")
        assert d is None
        assert err is not None


class TestWorkIDExtraction:
    """Test canonical Work ID normalization logic."""

    def test_clean_canonical_work_id(self):
        res = extract_canonical_work_id("WS/MP620/2024-2025/133166")
        assert res.extraction_success is True
        assert res.canonical_work_id == "WS/MP620/2024-2025/133166"

    def test_work_id_with_tabs_and_spaces(self):
        # As observed in Works Sanctioned: WS/\t MP620/2024-2025/133166-...
        res = extract_canonical_work_id("WS/\t MP620/2024-2025/133166-Construction of building")
        assert res.extraction_success is True
        assert res.canonical_work_id == "WS/MP620/2024-2025/133166"

    def test_work_id_embedded_with_hyphen(self):
        # As observed in Works Completed
        res = extract_canonical_work_id("WS/MP418/2024-2025/133409-Construction of roads, link roads")
        assert res.extraction_success is True
        assert res.canonical_work_id == "WS/MP418/2024-2025/133409"

    def test_work_id_lowercase(self):
        res = extract_canonical_work_id("ws/mp18218/2025-2026/233777")
        assert res.extraction_success is True
        assert res.canonical_work_id == "WS/MP18218/2025-2026/233777"

    def test_work_id_malformed(self):
        res = extract_canonical_work_id("INVALID_WORK_STRING")
        assert res.extraction_success is False
        assert res.canonical_work_id is None
        assert "No canonical Work ID pattern matched" in res.failure_reason

    def test_work_id_empty(self):
        res = extract_canonical_work_id("")
        assert res.extraction_success is False
        assert res.canonical_work_id is None


class TestGrandTotalDetection:
    """Test detection and removal of summary footer rows."""

    def test_detect_grand_total_row(self):
        row = ["Grand Total", "\xa0", "\xa0", "41,69,26,55,772.88"]
        assert is_grand_total_row(row) is True

        row_lower = ["grand total", "", "1000"]
        assert is_grand_total_row(row_lower) is True

    def test_normal_row_not_grand_total(self):
        row = ["1", "Normal/Others", "WS/MP620/2024-2025/133166", "Karnataka"]
        assert is_grand_total_row(row) is False


class TestFullDatasetIngestion:
    """Integration tests running against the actual supplied CSV files in data/raw."""

    @pytest.fixture(scope="module")
    def service(self):
        raw_dir = os.path.join(BASE_DIR, "data", "raw")
        return MPLADSDataIngestionService(raw_dir)

    def test_works_sanctioned_ingestion(self, service):
        records, report = service.load_works_sanctioned()
        assert report.total_raw_rows_read == 22001
        assert report.footer_rows_removed == 1
        assert report.valid_records_count == 22000
        assert report.work_ids_extracted_count == 22000
        assert report.work_id_extraction_success_rate == 100.0
        assert report.unique_canonical_work_ids == 22000  # 100% unique IDs in Sanctioned
        assert report.date_parsing_errors == 0
        assert report.amount_parsing_errors == 0
        assert len(records) == 22000

    def test_expenditure_ingestion(self, service):
        records, report = service.load_expenditure()
        assert report.total_raw_rows_read == 6001
        assert report.footer_rows_removed == 1
        assert report.valid_records_count == 6000
        assert report.work_ids_extracted_count == 6000
        assert report.work_id_extraction_success_rate == 100.0
        assert report.unique_canonical_work_ids == 4719
        assert report.date_parsing_errors == 0
        assert report.amount_parsing_errors == 0
        assert len(records) == 6000

    def test_works_completed_ingestion(self, service):
        records, report = service.load_works_completed()
        assert report.total_raw_rows_read == 3001
        assert report.footer_rows_removed == 1
        assert report.valid_records_count == 3000
        assert report.work_ids_extracted_count == 3000
        assert report.work_id_extraction_success_rate == 100.0
        assert report.unique_canonical_work_ids == 3000
        assert report.date_parsing_errors == 0
        # Exactly 3 rows in raw Works Completed have missing/empty Amount Disbursed (Rows 2210, 2316, 2361)
        assert report.amount_parsing_errors == 3
        assert len(records) == 3000

    def test_allocated_limits_ingestion(self, service):
        records, report = service.load_allocated_limits()
        assert report.total_raw_rows_read == 544
        assert report.footer_rows_removed == 1
        assert report.valid_records_count == 543
        assert len(records) == 543

    def test_calamity_consents_ingestion(self, service):
        records, report = service.load_calamity_consents()
        assert report.total_raw_rows_read == 13
        assert report.footer_rows_removed == 1
        assert report.valid_records_count == 12
        assert len(records) == 12

    def test_dataset_save_and_file_creation(self, service, tmp_path):
        saved = service.save_processed_datasets(str(tmp_path))
        assert os.path.exists(saved["works_sanctioned"])
        assert os.path.exists(saved["expenditure"])
        assert os.path.exists(saved["works_completed"])
        assert os.path.exists(saved["allocated_limits"])
        assert os.path.exists(saved["calamity_consents"])
