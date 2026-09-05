"""MPLADS Data Ingestion and Normalization Pipeline.

Implements robust parsing, cleaning, and canonical Work ID extraction
for official MPLADS/eSAKSHI CSV exports per the project specification.
"""

import csv
import logging
import os
import re
from datetime import datetime, date
from typing import Dict, List, Optional, Tuple, Any

from backend.models.schemas import (
    WorkIDExtractionResult,
    WorkSanctionedRecord,
    ExpenditureRecord,
    WorkCompletedRecord,
    MPAllocatedLimitRecord,
    CalamityConsentRecord,
    IngestionReport,
)

logger = logging.getLogger(__name__)

# Canonical Work ID Regex patterns
# Primary pattern: e.g. WS/MP620/2024-2025/133166
PRIMARY_WORK_ID_PATTERN = re.compile(
    r"([A-Z0-9]+/[A-Z0-9]+/\d{4}-\d{4}/\d+)", re.IGNORECASE
)
# Secondary fallback pattern if financial year format slightly varies:
SECONDARY_WORK_ID_PATTERN = re.compile(
    r"([A-Z0-9]+/[A-Z0-9]+/[A-Z0-9_-]+/\d+)", re.IGNORECASE
)


def clean_text(val: Optional[str]) -> str:
    """Strip leading/trailing whitespace, non-breaking spaces, and normalize internal spaces."""
    if val is None:
        return ""
    # Replace non-breaking space and control chars
    s = val.replace("\xa0", " ").strip()
    # Normalize multiple whitespace chars into single space
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def parse_amount(val: Optional[str]) -> Tuple[Optional[float], Optional[str]]:
    """Safely parse monetary amounts.

    Returns (amount, error_reason).
    """
    if val is None:
        return None, "Value is None"
    s = clean_text(val)
    if not s:
        return None, "Empty amount string"
    # Remove currency symbols (₹, Rs), commas, and spaces
    s_cleaned = re.sub(r"[₹\u20b9\s,]", "", s)
    try:
        amt = float(s_cleaned)
        return amt, None
    except ValueError:
        return None, f"Cannot convert '{val}' to float"


def parse_date(val: Optional[str], date_format: str = "%d-%b-%Y") -> Tuple[Optional[date], Optional[str]]:
    """Safely parse dates using the confirmed MPLADS format (%d-%b-%Y).

    Returns (date_obj, error_reason).
    """
    if val is None:
        return None, "Date is None"
    s = clean_text(val)
    if not s:
        return None, "Empty date string"
    try:
        dt = datetime.strptime(s, date_format)
        return dt.date(), None
    except ValueError:
        # Fallback check for YYYY-MM-DD or DD/MM/YYYY
        for alt_fmt in ["%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"]:
            try:
                dt = datetime.strptime(s, alt_fmt)
                return dt.date(), None
            except ValueError:
                pass
        return None, f"Cannot parse date '{val}' with format '{date_format}'"


def extract_canonical_work_id(raw_val: Optional[str]) -> WorkIDExtractionResult:
    """Extract canonical Work ID from a raw Work string or Work ID string.

    Handles:
    - tabs e.g. 'WS/\\t MP620/...'
    - spaces inside or around slashes e.g. 'WS / MP...'
    - embedded Work IDs followed by a hyphen and description
    - trailing punctuation or hyphens

    Canonical output format:
    WS/MP<id>/<financial-year>/<number>
    """
    if raw_val is None:
        return WorkIDExtractionResult(
            original_text="",
            canonical_work_id=None,
            extraction_success=False,
            failure_reason="Raw value is None",
        )

    raw_cleaned = raw_val.replace("\xa0", " ").strip()
    if not raw_cleaned:
        return WorkIDExtractionResult(
            original_text=raw_val,
            canonical_work_id=None,
            extraction_success=False,
            failure_reason="Raw value is empty",
        )

    # 1. Normalize tabs and whitespace around slashes:
    # 'WS/\t MP620' -> 'WS/MP620'
    normalized = re.sub(r"\s*/\s*", "/", raw_cleaned)
    # Collapse any remaining internal whitespace
    normalized = re.sub(r"\s+", " ", normalized)

    # 2. Search for primary canonical pattern
    match = PRIMARY_WORK_ID_PATTERN.search(normalized)
    if match:
        canonical_id = match.group(1).upper().rstrip("-").rstrip("/")
        return WorkIDExtractionResult(
            original_text=raw_val,
            canonical_work_id=canonical_id,
            extraction_success=True,
            failure_reason=None,
        )

    # 3. Fallback search
    match2 = SECONDARY_WORK_ID_PATTERN.search(normalized)
    if match2:
        canonical_id = match2.group(1).upper().rstrip("-").rstrip("/")
        return WorkIDExtractionResult(
            original_text=raw_val,
            canonical_work_id=canonical_id,
            extraction_success=True,
            failure_reason=None,
        )

    return WorkIDExtractionResult(
        original_text=raw_val,
        canonical_work_id=None,
        extraction_success=False,
        failure_reason="No canonical Work ID pattern matched",
    )


def is_grand_total_row(row: List[str]) -> bool:
    """Detect if a CSV row is the summary 'Grand Total' footer row."""
    if not row:
        return False
    first_col = clean_text(row[0]).lower()
    if "grand total" in first_col:
        return True
    # If first col is empty and the rest has summary totals
    if not first_col and any("total" in clean_text(c).lower() for c in row):
        return True
    return False


class MPLADSDataIngestionService:
    """Service to load, clean, normalize, and profile all MPLADS public CSV files."""

    def __init__(self, raw_data_dir: str):
        self.raw_data_dir = raw_data_dir
        self.reports: Dict[str, IngestionReport] = {}

    def _open_csv(self, filename: str) -> Tuple[List[str], List[List[str]]]:
        filepath = os.path.join(self.raw_data_dir, filename)
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Source CSV file not found: {filepath}")

        # UTF-8 with BOM handling (utf-8-sig)
        with open(filepath, "r", encoding="utf-8-sig", errors="replace") as f:
            reader = csv.reader(f)
            try:
                header = next(reader)
            except StopIteration:
                return [], []
            rows = [r for r in reader if r]
        return header, rows

    def load_works_sanctioned(
        self, filename: str = "Works Sanctioned.csv"
    ) -> Tuple[List[WorkSanctionedRecord], IngestionReport]:
        """Ingest and normalize Works Sanctioned.csv."""
        header, raw_rows = self._open_csv(filename)
        records: List[WorkSanctionedRecord] = []
        footer_rows: List[List[str]] = []
        malformed_rows: List[Dict[str, Any]] = []
        missing_fields: Dict[str, int] = {}
        unique_work_ids = set()

        header_indices = {clean_text(h): idx for idx, h in enumerate(header)}
        # Expected columns
        sr_idx = header_indices.get("Sr. No.", 0)
        cat_idx = header_indices.get("Work category", 1)
        work_idx = header_indices.get("Work", 2)
        state_idx = header_indices.get("State", 3)
        ida_idx = header_indices.get("IDA", 4)
        mp_idx = header_indices.get("Hon'ble Members of Parliament", 5)
        const_idx = header_indices.get("Constituency", 6)
        desc_idx = header_indices.get("Work description", 7)
        rec_date_idx = header_indices.get("Recommended date", 8)
        sanc_date_idx = header_indices.get("Sanction Date", 9)
        amt_idx = header_indices.get("Sanction Amount ( ₹ )", 10)
        if amt_idx is None:
            # Handle potential character encoding difference
            for k, v in header_indices.items():
                if "sanction amount" in k.lower():
                    amt_idx = v
                    break
        status_idx = header_indices.get("Work Status", 11)

        date_err_count = 0
        amt_err_count = 0
        extracted_wid_count = 0

        for row_idx, row in enumerate(raw_rows, start=1):
            if is_grand_total_row(row):
                footer_rows.append(row)
                continue

            # Check if row is purely whitespace
            if not any(clean_text(c) for c in row):
                continue

            raw_work = row[work_idx] if work_idx < len(row) else ""
            ext_res = extract_canonical_work_id(raw_work)
            if ext_res.extraction_success and ext_res.canonical_work_id:
                canonical_id = ext_res.canonical_work_id
                extracted_wid_count += 1
                unique_work_ids.add(canonical_id)
            else:
                canonical_id = f"FAILED_ROW_{row_idx}"
                malformed_rows.append({
                    "row_number": row_idx,
                    "reason": f"Work ID extraction failed: {ext_res.failure_reason}",
                    "raw_work": raw_work,
                })

            raw_amt = row[amt_idx] if amt_idx < len(row) else ""
            amt, amt_err = parse_amount(raw_amt)
            if amt_err or amt is None:
                amt_err_count += 1
                amt = None

            raw_rec_d = row[rec_date_idx] if rec_date_idx < len(row) else ""
            rec_d, rec_err = parse_date(raw_rec_d)
            if rec_err and raw_rec_d.strip():
                date_err_count += 1

            raw_sanc_d = row[sanc_date_idx] if sanc_date_idx < len(row) else ""
            sanc_d, sanc_err = parse_date(raw_sanc_d)
            if sanc_err and raw_sanc_d.strip():
                date_err_count += 1

            # Track missing fields
            raw_desc = clean_text(row[desc_idx]) if desc_idx < len(row) else ""
            if not raw_desc:
                missing_fields["work_description"] = missing_fields.get("work_description", 0) + 1

            try:
                sr_val = int(clean_text(row[sr_idx]))
            except ValueError:
                sr_val = row_idx

            record = WorkSanctionedRecord(
                sr_no=sr_val,
                work_category=clean_text(row[cat_idx]) if cat_idx < len(row) else "",
                original_work_field=raw_work,
                canonical_work_id=canonical_id,
                work_id_extraction_success=ext_res.extraction_success,
                state=clean_text(row[state_idx]) if state_idx < len(row) else "",
                ida=clean_text(row[ida_idx]) if ida_idx < len(row) else "",
                mp_name=clean_text(row[mp_idx]) if mp_idx < len(row) else "",
                constituency=clean_text(row[const_idx]) if const_idx < len(row) else "",
                work_description=raw_desc,
                recommended_date=rec_d,
                sanction_date=sanc_d,
                sanction_amount=amt,
                work_status=clean_text(row[status_idx]) if status_idx < len(row) else "",
            )
            records.append(record)

        total_valid = len(records)
        succ_rate = (extracted_wid_count / total_valid * 100) if total_valid > 0 else 0.0

        report = IngestionReport(
            dataset_name="Works Sanctioned",
            total_raw_rows_read=len(raw_rows),
            footer_rows_removed=len(footer_rows),
            valid_records_count=total_valid,
            malformed_rows_count=len(malformed_rows),
            work_ids_extracted_count=extracted_wid_count,
            work_id_extraction_success_rate=round(succ_rate, 2),
            unique_canonical_work_ids=len(unique_work_ids),
            missing_fields_summary=missing_fields,
            date_parsing_errors=date_err_count,
            amount_parsing_errors=amt_err_count,
            malformed_rows=malformed_rows[:10],
        )
        self.reports["works_sanctioned"] = report
        return records, report

    def load_expenditure(
        self, filename: str = "Expenditure on Completed and On-going Works as on Date.csv"
    ) -> Tuple[List[ExpenditureRecord], IngestionReport]:
        """Ingest and normalize Expenditure on Completed and On-going Works as on Date.csv."""
        header, raw_rows = self._open_csv(filename)
        records: List[ExpenditureRecord] = []
        footer_rows: List[List[str]] = []
        malformed_rows: List[Dict[str, Any]] = []
        missing_fields: Dict[str, int] = {}
        unique_work_ids = set()

        header_indices = {clean_text(h): idx for idx, h in enumerate(header)}
        sr_idx = header_indices.get("Sr. No.", 0)
        state_idx = header_indices.get("State", 1)
        work_idx = header_indices.get("Work", 2)
        wid_idx = header_indices.get("Work ID", 3)
        ida_idx = header_indices.get("IDA", 4)
        mp_idx = header_indices.get("Hon'ble Members of Parliament", 5)
        const_idx = header_indices.get("Constituency", 6)
        exp_date_idx = header_indices.get("Expenditure Date", 7)
        vendor_idx = header_indices.get("Vendor Name", 8)
        status_idx = header_indices.get("Payment Status", 9)
        amt_idx = header_indices.get("Fund Disbursed Amount ( ₹ )", 10)
        if amt_idx is None:
            for k, v in header_indices.items():
                if "fund disbursed" in k.lower():
                    amt_idx = v
                    break

        date_err_count = 0
        amt_err_count = 0
        extracted_wid_count = 0

        for row_idx, row in enumerate(raw_rows, start=1):
            if is_grand_total_row(row):
                footer_rows.append(row)
                continue
            if not any(clean_text(c) for c in row):
                continue

            raw_wid = row[wid_idx] if wid_idx < len(row) else ""
            ext_res = extract_canonical_work_id(raw_wid)
            if ext_res.extraction_success and ext_res.canonical_work_id:
                canonical_id = ext_res.canonical_work_id
                extracted_wid_count += 1
                unique_work_ids.add(canonical_id)
            else:
                canonical_id = f"FAILED_EXP_ROW_{row_idx}"
                malformed_rows.append({
                    "row_number": row_idx,
                    "reason": f"Work ID extraction failed: {ext_res.failure_reason}",
                    "raw_work_id": raw_wid,
                })

            raw_amt = row[amt_idx] if amt_idx < len(row) else ""
            amt, amt_err = parse_amount(raw_amt)
            if amt_err or amt is None:
                amt_err_count += 1
                amt = None

            raw_d = row[exp_date_idx] if exp_date_idx < len(row) else ""
            d_val, d_err = parse_date(raw_d)
            if d_err and raw_d.strip():
                date_err_count += 1

            raw_vendor = clean_text(row[vendor_idx]) if vendor_idx < len(row) else ""
            if not raw_vendor:
                missing_fields["vendor_name"] = missing_fields.get("vendor_name", 0) + 1

            try:
                sr_val = int(clean_text(row[sr_idx]))
            except ValueError:
                sr_val = row_idx

            record = ExpenditureRecord(
                sr_no=sr_val,
                state=clean_text(row[state_idx]) if state_idx < len(row) else "",
                work_title=clean_text(row[work_idx]) if work_idx < len(row) else "",
                original_work_id_field=raw_wid,
                canonical_work_id=canonical_id,
                work_id_extraction_success=ext_res.extraction_success,
                ida=clean_text(row[ida_idx]) if ida_idx < len(row) else "",
                mp_name=clean_text(row[mp_idx]) if mp_idx < len(row) else "",
                constituency=clean_text(row[const_idx]) if const_idx < len(row) else "",
                expenditure_date=d_val,
                vendor_name=raw_vendor,
                payment_status=clean_text(row[status_idx]) if status_idx < len(row) else "",
                fund_disbursed_amount=amt,
            )
            records.append(record)

        total_valid = len(records)
        succ_rate = (extracted_wid_count / total_valid * 100) if total_valid > 0 else 0.0

        report = IngestionReport(
            dataset_name="Expenditure",
            total_raw_rows_read=len(raw_rows),
            footer_rows_removed=len(footer_rows),
            valid_records_count=total_valid,
            malformed_rows_count=len(malformed_rows),
            work_ids_extracted_count=extracted_wid_count,
            work_id_extraction_success_rate=round(succ_rate, 2),
            unique_canonical_work_ids=len(unique_work_ids),
            missing_fields_summary=missing_fields,
            date_parsing_errors=date_err_count,
            amount_parsing_errors=amt_err_count,
            malformed_rows=malformed_rows[:10],
        )
        self.reports["expenditure"] = report
        return records, report

    def load_works_completed(
        self, filename: str = "Works Completed.csv"
    ) -> Tuple[List[WorkCompletedRecord], IngestionReport]:
        """Ingest and normalize Works Completed.csv."""
        header, raw_rows = self._open_csv(filename)
        records: List[WorkCompletedRecord] = []
        footer_rows: List[List[str]] = []
        malformed_rows: List[Dict[str, Any]] = []
        missing_fields: Dict[str, int] = {}
        unique_work_ids = set()

        header_indices = {clean_text(h): idx for idx, h in enumerate(header)}
        sr_idx = header_indices.get("Sr. No.", 0)
        cat_idx = header_indices.get("Work Category", 1)
        work_idx = header_indices.get("Work", 2)
        state_idx = header_indices.get("State", 3)
        ida_idx = header_indices.get("IDA", 4)
        desc_idx = header_indices.get("Work Description", 5)
        mp_idx = header_indices.get("Hon'ble Members of Parliament", 6)
        const_idx = header_indices.get("Constituency", 7)
        image_idx = header_indices.get("Image", 8)
        comp_date_idx = header_indices.get("Completion Date", 9)
        amt_idx = header_indices.get("Amount Disbursed ( ₹ )", 10)
        if amt_idx is None:
            for k, v in header_indices.items():
                if "amount disbursed" in k.lower():
                    amt_idx = v
                    break

        date_err_count = 0
        amt_err_count = 0
        extracted_wid_count = 0

        for row_idx, row in enumerate(raw_rows, start=1):
            if is_grand_total_row(row):
                footer_rows.append(row)
                continue
            if not any(clean_text(c) for c in row):
                continue

            raw_work = row[work_idx] if work_idx < len(row) else ""
            ext_res = extract_canonical_work_id(raw_work)
            if ext_res.extraction_success and ext_res.canonical_work_id:
                canonical_id = ext_res.canonical_work_id
                extracted_wid_count += 1
                unique_work_ids.add(canonical_id)
            else:
                canonical_id = f"FAILED_COMP_ROW_{row_idx}"
                malformed_rows.append({
                    "row_number": row_idx,
                    "reason": f"Work ID extraction failed: {ext_res.failure_reason}",
                    "raw_work": raw_work,
                })

            raw_amt = row[amt_idx] if amt_idx < len(row) else ""
            amt, amt_err = parse_amount(raw_amt)
            if amt_err or amt is None:
                amt_err_count += 1
                amt = None

            raw_d = row[comp_date_idx] if comp_date_idx < len(row) else ""
            d_val, d_err = parse_date(raw_d)
            if d_err and raw_d.strip():
                date_err_count += 1

            raw_image = clean_text(row[image_idx]) if image_idx < len(row) else ""
            img_available = (raw_image.lower() == "images")
            if not raw_image or raw_image.lower() == "n/a":
                missing_fields["evidence_image"] = missing_fields.get("evidence_image", 0) + 1

            raw_desc = clean_text(row[desc_idx]) if desc_idx < len(row) else ""
            if not raw_desc:
                missing_fields["work_description"] = missing_fields.get("work_description", 0) + 1

            try:
                sr_val = int(clean_text(row[sr_idx]))
            except ValueError:
                sr_val = row_idx

            record = WorkCompletedRecord(
                sr_no=sr_val,
                work_category=clean_text(row[cat_idx]) if cat_idx < len(row) else "",
                original_work_field=raw_work,
                canonical_work_id=canonical_id,
                work_id_extraction_success=ext_res.extraction_success,
                state=clean_text(row[state_idx]) if state_idx < len(row) else "",
                ida=clean_text(row[ida_idx]) if ida_idx < len(row) else "",
                work_description=raw_desc,
                mp_name=clean_text(row[mp_idx]) if mp_idx < len(row) else "",
                constituency=clean_text(row[const_idx]) if const_idx < len(row) else "",
                image_raw_value=raw_image,
                evidence_image_available=img_available,
                completion_date=d_val,
                amount_disbursed=amt,
            )
            records.append(record)

        total_valid = len(records)
        succ_rate = (extracted_wid_count / total_valid * 100) if total_valid > 0 else 0.0

        report = IngestionReport(
            dataset_name="Works Completed",
            total_raw_rows_read=len(raw_rows),
            footer_rows_removed=len(footer_rows),
            valid_records_count=total_valid,
            malformed_rows_count=len(malformed_rows),
            work_ids_extracted_count=extracted_wid_count,
            work_id_extraction_success_rate=round(succ_rate, 2),
            unique_canonical_work_ids=len(unique_work_ids),
            missing_fields_summary=missing_fields,
            date_parsing_errors=date_err_count,
            amount_parsing_errors=amt_err_count,
            malformed_rows=malformed_rows[:10],
        )
        self.reports["works_completed"] = report
        return records, report

    def load_allocated_limits(
        self, filename: str = "Allocated Limit for Honble MPs.csv"
    ) -> Tuple[List[MPAllocatedLimitRecord], IngestionReport]:
        """Ingest and normalize Allocated Limit for Honble MPs.csv."""
        header, raw_rows = self._open_csv(filename)
        records: List[MPAllocatedLimitRecord] = []
        footer_rows: List[List[str]] = []
        malformed_rows: List[Dict[str, Any]] = []
        missing_fields: Dict[str, int] = {}

        header_indices = {clean_text(h): idx for idx, h in enumerate(header)}
        sr_idx = header_indices.get("Sr. No.", 0)
        state_idx = header_indices.get("State", 1)
        mp_idx = header_indices.get("Hon'ble Members of Parliaments", 2)
        const_idx = header_indices.get("Constituency", 3)
        amt_idx = header_indices.get("Allocated AMOUNT ( ₹ )", 4)
        if amt_idx is None:
            for k, v in header_indices.items():
                if "allocated amount" in k.lower():
                    amt_idx = v
                    break

        amt_err_count = 0

        for row_idx, row in enumerate(raw_rows, start=1):
            if is_grand_total_row(row):
                footer_rows.append(row)
                continue
            if not any(clean_text(c) for c in row):
                continue

            raw_amt = row[amt_idx] if amt_idx < len(row) else ""
            amt, amt_err = parse_amount(raw_amt)
            if amt_err or amt is None:
                amt_err_count += 1
                amt = None

            raw_mp = clean_text(row[mp_idx]) if mp_idx < len(row) else ""
            raw_const = clean_text(row[const_idx]) if const_idx < len(row) else ""
            if not raw_mp:
                missing_fields["mp_name"] = missing_fields.get("mp_name", 0) + 1
            if not raw_const:
                missing_fields["constituency"] = missing_fields.get("constituency", 0) + 1

            try:
                sr_val = int(clean_text(row[sr_idx]))
            except ValueError:
                sr_val = row_idx

            record = MPAllocatedLimitRecord(
                sr_no=sr_val,
                state=clean_text(row[state_idx]) if state_idx < len(row) else "",
                mp_name=raw_mp,
                constituency=raw_const,
                allocated_amount=amt,
            )
            records.append(record)

        total_valid = len(records)
        report = IngestionReport(
            dataset_name="Allocated Limit for Honble MPs",
            total_raw_rows_read=len(raw_rows),
            footer_rows_removed=len(footer_rows),
            valid_records_count=total_valid,
            malformed_rows_count=len(malformed_rows),
            work_ids_extracted_count=0,
            work_id_extraction_success_rate=0.0,
            unique_canonical_work_ids=0,
            missing_fields_summary=missing_fields,
            date_parsing_errors=0,
            amount_parsing_errors=amt_err_count,
            malformed_rows=malformed_rows[:10],
        )
        self.reports["allocated_limits"] = report
        return records, report

    def load_calamity_consents(
        self, filename: str = "Amount consented for Calamity.csv"
    ) -> Tuple[List[CalamityConsentRecord], IngestionReport]:
        """Ingest and normalize Amount consented for Calamity.csv."""
        header, raw_rows = self._open_csv(filename)
        records: List[CalamityConsentRecord] = []
        footer_rows: List[List[str]] = []
        malformed_rows: List[Dict[str, Any]] = []
        missing_fields: Dict[str, int] = {}

        header_indices = {clean_text(h): idx for idx, h in enumerate(header)}
        sr_idx = header_indices.get("Sr. No.", 0)
        type_idx = header_indices.get("Calamity Type", 1)
        name_idx = header_indices.get("Calamity Name", 2)
        mp_idx = header_indices.get("Hon'ble Members of Parliament", 3)
        date_idx = header_indices.get("Date of Consent", 4)
        amt_idx = header_indices.get("Consent Amount ( ₹ )", 5)
        if amt_idx is None:
            for k, v in header_indices.items():
                if "consent amount" in k.lower():
                    amt_idx = v
                    break

        date_err_count = 0
        amt_err_count = 0

        for row_idx, row in enumerate(raw_rows, start=1):
            if is_grand_total_row(row):
                footer_rows.append(row)
                continue
            if not any(clean_text(c) for c in row):
                continue

            raw_amt = row[amt_idx] if amt_idx < len(row) else ""
            amt, amt_err = parse_amount(raw_amt)
            if amt_err or amt is None:
                amt_err_count += 1
                amt = None

            raw_d = row[date_idx] if date_idx < len(row) else ""
            d_val, d_err = parse_date(raw_d)
            if d_err and raw_d.strip():
                date_err_count += 1

            raw_mp = clean_text(row[mp_idx]) if mp_idx < len(row) else ""
            if not raw_mp:
                missing_fields["mp_name"] = missing_fields.get("mp_name", 0) + 1

            try:
                sr_val = int(clean_text(row[sr_idx]))
            except ValueError:
                sr_val = row_idx

            record = CalamityConsentRecord(
                sr_no=sr_val,
                calamity_type=clean_text(row[type_idx]) if type_idx < len(row) else "",
                calamity_name=clean_text(row[name_idx]) if name_idx < len(row) else "",
                mp_name=raw_mp,
                date_of_consent=d_val,
                consent_amount=amt,
            )
            records.append(record)

        total_valid = len(records)
        report = IngestionReport(
            dataset_name="Amount consented for Calamity",
            total_raw_rows_read=len(raw_rows),
            footer_rows_removed=len(footer_rows),
            valid_records_count=total_valid,
            malformed_rows_count=len(malformed_rows),
            work_ids_extracted_count=0,
            work_id_extraction_success_rate=0.0,
            unique_canonical_work_ids=0,
            missing_fields_summary=missing_fields,
            date_parsing_errors=date_err_count,
            amount_parsing_errors=amt_err_count,
            malformed_rows=malformed_rows[:10],
        )
        self.reports["calamity_consents"] = report
        return records, report

    def save_processed_datasets(self, processed_dir: str):
        """Save normalized records to clean CSV files in data/processed/."""
        os.makedirs(processed_dir, exist_ok=True)

        # 1. Works Sanctioned
        sanc_records, _ = self.load_works_sanctioned()
        sanc_path = os.path.join(processed_dir, "works_sanctioned_cleaned.csv")
        with open(sanc_path, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([
                "sr_no", "work_category", "canonical_work_id", "original_work_field",
                "work_id_extraction_success", "state", "ida", "mp_name", "constituency",
                "work_description", "recommended_date", "sanction_date", "sanction_amount",
                "work_status"
            ])
            for r in sanc_records:
                writer.writerow([
                    r.sr_no, r.work_category, r.canonical_work_id, r.original_work_field,
                    r.work_id_extraction_success, r.state, r.ida, r.mp_name, r.constituency,
                    r.work_description,
                    r.recommended_date.isoformat() if r.recommended_date else "",
                    r.sanction_date.isoformat() if r.sanction_date else "",
                    r.sanction_amount if r.sanction_amount is not None else "",
                    r.work_status
                ])

        # 2. Expenditure
        exp_records, _ = self.load_expenditure()
        exp_path = os.path.join(processed_dir, "expenditure_cleaned.csv")
        with open(exp_path, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([
                "sr_no", "canonical_work_id", "original_work_id_field", "work_id_extraction_success",
                "state", "work_title", "ida", "mp_name", "constituency", "expenditure_date",
                "vendor_name", "payment_status", "fund_disbursed_amount"
            ])
            for r in exp_records:
                writer.writerow([
                    r.sr_no, r.canonical_work_id, r.original_work_id_field, r.work_id_extraction_success,
                    r.state, r.work_title, r.ida, r.mp_name, r.constituency,
                    r.expenditure_date.isoformat() if r.expenditure_date else "",
                    r.vendor_name, r.payment_status,
                    r.fund_disbursed_amount if r.fund_disbursed_amount is not None else ""
                ])

        # 3. Works Completed
        comp_records, _ = self.load_works_completed()
        comp_path = os.path.join(processed_dir, "works_completed_cleaned.csv")
        with open(comp_path, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([
                "sr_no", "work_category", "canonical_work_id", "original_work_field",
                "work_id_extraction_success", "state", "ida", "work_description",
                "mp_name", "constituency", "image_raw_value", "evidence_image_available",
                "completion_date", "amount_disbursed"
            ])
            for r in comp_records:
                writer.writerow([
                    r.sr_no, r.work_category, r.canonical_work_id, r.original_work_field,
                    r.work_id_extraction_success, r.state, r.ida, r.work_description,
                    r.mp_name, r.constituency, r.image_raw_value, r.evidence_image_available,
                    r.completion_date.isoformat() if r.completion_date else "",
                    r.amount_disbursed if r.amount_disbursed is not None else ""
                ])

        # 4. Allocated Limits
        alloc_records, _ = self.load_allocated_limits()
        alloc_path = os.path.join(processed_dir, "allocated_limits_cleaned.csv")
        with open(alloc_path, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["sr_no", "state", "mp_name", "constituency", "allocated_amount"])
            for r in alloc_records:
                writer.writerow([
                    r.sr_no, r.state, r.mp_name, r.constituency,
                    r.allocated_amount if r.allocated_amount is not None else ""
                ])

        # 5. Calamity Consents
        cal_records, _ = self.load_calamity_consents()
        cal_path = os.path.join(processed_dir, "calamity_consents_cleaned.csv")
        with open(cal_path, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["sr_no", "calamity_type", "calamity_name", "mp_name", "date_of_consent", "consent_amount"])
            for r in cal_records:
                writer.writerow([
                    r.sr_no, r.calamity_type, r.calamity_name, r.mp_name,
                    r.date_of_consent.isoformat() if r.date_of_consent else "",
                    r.consent_amount if r.consent_amount is not None else ""
                ])

        return {
            "works_sanctioned": sanc_path,
            "expenditure": exp_path,
            "works_completed": comp_path,
            "allocated_limits": alloc_path,
            "calamity_consents": cal_path,
        }
