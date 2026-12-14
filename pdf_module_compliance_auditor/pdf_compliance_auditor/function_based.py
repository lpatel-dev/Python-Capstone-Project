"""Functional implementation of the PDF module compliance auditor."""
from __future__ import annotations

import logging
import re
from functools import reduce
from pathlib import Path
from typing import Any, Callable, Iterable, Iterator, Mapping

from .common import (
    ALLOWED_STATUSES, MODULE_CODE_PATTERN, REQUIRED_FIELDS, build_report,
    discover_manifests, iter_manifest_records, logged_timing, parse_bool,
    write_report, InvalidRowError, EmptyManifestError,
)

LOGGER = logging.getLogger(__name__)


def make_positive_validator(field: str) -> Callable[[Any], bool]:
    """Create a closure validating a positive numeric field."""
    def validate(value: Any) -> bool:
        try:
            return float(value) > 0
        except (TypeError, ValueError):
            return False
    validate.__name__ = f"positive_{field}_validator"
    return validate


def validate_record(record: Mapping[str, Any]) -> list[str]:
    """Return stable issue codes for every failed business rule."""
    issues: list[str] = []
    filename = record.get("filename")
    module = record.get("module_code")
    if not isinstance(filename, str) or not filename.strip() or not filename.lower().endswith(".pdf"):
        issues.append("INVALID_FILENAME")
    if not isinstance(module, str) or not MODULE_CODE_PATTERN.fullmatch(module):
        issues.append("INVALID_MODULE_CODE")
    try:
        raw_page_count = record.get("page_count")
        parsed_page_count = int(raw_page_count)
        if parsed_page_count <= 0 or str(raw_page_count).strip() != str(parsed_page_count):
            issues.append("INVALID_PAGE_COUNT")
    except (TypeError, ValueError):
        issues.append("INVALID_PAGE_COUNT")
    try:
        if not make_positive_validator("file_size_kb")(record.get("file_size_kb")):
            issues.append("INVALID_FILE_SIZE")
    except (TypeError, ValueError):
        issues.append("INVALID_FILE_SIZE")
    for field, code in (("has_toc", "INVALID_HAS_TOC"),
                        ("has_images", "INVALID_HAS_IMAGES")):
        try:
            parse_bool(record.get(field))
        except (TypeError, ValueError):
            issues.append(code)
    if record.get("status") not in ALLOWED_STATUSES:
        issues.append("INVALID_STATUS")
    if not isinstance(record.get("author"), str) or not record.get("author", "").strip():
        issues.append("MISSING_AUTHOR")
    return issues


def iter_rows(path: Path) -> Iterator[dict[str, Any]]:
    """Generator yielding rows from every manifest under a file or directory."""
    for manifest in discover_manifests(path):
        yield from iter_manifest_records(manifest)


@logged_timing
def audit(input_path: str | Path, output_path: str | Path | None = None) -> dict[str, Any]:
    """Audit all manifests and optionally write the combined JSON report."""
    source = Path(input_path)
    records: list[tuple[str, str, bool, list[str]]] = []
    found = False
    try:
        manifests = list(discover_manifests(source))
        for manifest in manifests:
            found = True
            for row in iter_manifest_records(manifest):
                issues = validate_record(row)
                records.append((
                    str(row.get("filename") or ""),
                    str(row.get("module_code") or ""),
                    not issues,
                    issues,
                ))
        if not records:
            LOGGER.warning("Input contains no manifest records: %s", source)
    except (OSError, InvalidRowError):
        LOGGER.exception("Unable to audit input %s", source)
        raise
    else:
        report = build_report(records)
        if output_path is not None:
            write_report(report, Path(output_path))
        return report
    finally:
        LOGGER.debug("Function-based audit finished; discovered=%s", found)
