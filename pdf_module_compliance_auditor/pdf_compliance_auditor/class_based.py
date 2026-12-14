"""Object-oriented implementation of the PDF module compliance auditor."""
from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Iterable, Iterator, Mapping

from .common import (
    ALLOWED_STATUSES, MODULE_CODE_PATTERN, build_report, discover_manifests,
    iter_manifest_records, parse_bool, write_report, InvalidRowError,
)

LOGGER = logging.getLogger(__name__)


class Validator:
    """Base class for a single-field validation rule."""
    code = "INVALID_VALUE"

    def validate(self, record: Mapping[str, Any]) -> bool:
        """Return True when the record passes this validator."""
        raise NotImplementedError

    def __str__(self) -> str:
        return f"{self.__class__.__name__}({self.code})"

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}()"

    def __eq__(self, other: object) -> bool:
        return isinstance(other, self.__class__) and self.code == other.code


class FilenameValidator(Validator):
    code = "INVALID_FILENAME"

    def validate(self, record: Mapping[str, Any]) -> bool:
        value = record.get("filename")
        return isinstance(value, str) and bool(value.strip()) and value.lower().endswith(".pdf")


class ModuleCodeValidator(Validator):
    code = "INVALID_MODULE_CODE"

    def validate(self, record: Mapping[str, Any]) -> bool:
        value = record.get("module_code")
        return isinstance(value, str) and bool(MODULE_CODE_PATTERN.fullmatch(value))


class PageCountValidator(Validator):
    code = "INVALID_PAGE_COUNT"

    def validate(self, record: Mapping[str, Any]) -> bool:
        try:
            raw_value = record.get("page_count")
            parsed_value = int(raw_value)
            return parsed_value > 0 and str(raw_value).strip() == str(parsed_value)
        except (TypeError, ValueError):
            return False


class FileSizeValidator(Validator):
    code = "INVALID_FILE_SIZE"

    def validate(self, record: Mapping[str, Any]) -> bool:
        try:
            return float(record.get("file_size_kb")) > 0
        except (TypeError, ValueError):
            return False


class BooleanFieldValidator(Validator):
    """Validate either has_toc or has_images using the shared strict parser."""

    def __init__(self, field: str, code: str) -> None:
        self.field = field
        self.code = code

    def validate(self, record: Mapping[str, Any]) -> bool:
        try:
            parse_bool(record.get(self.field))
            return True
        except (TypeError, ValueError):
            return False


class StatusValidator(Validator):
    code = "INVALID_STATUS"

    def validate(self, record: Mapping[str, Any]) -> bool:
        return record.get("status") in ALLOWED_STATUSES


class AuthorValidator(Validator):
    code = "MISSING_AUTHOR"

    def validate(self, record: Mapping[str, Any]) -> bool:
        value = record.get("author")
        return isinstance(value, str) and bool(value.strip())


class PDFComplianceAuditor:
    """Run the class-based validation pipeline over manifests."""

    auditor_name = "PDF Module Compliance Auditor"

    def __init__(self, validators: list[Validator] | None = None) -> None:
        self.validators = validators or [
            FilenameValidator(), ModuleCodeValidator(), PageCountValidator(),
            FileSizeValidator(), BooleanFieldValidator("has_toc", "INVALID_HAS_TOC"),
            BooleanFieldValidator("has_images", "INVALID_HAS_IMAGES"),
            StatusValidator(), AuthorValidator(),
        ]
        self.processed_count = 0

    @classmethod
    def default(cls) -> "PDFComplianceAuditor":
        """Construct an auditor with the standard business rules."""
        return cls()

    @staticmethod
    def supported_formats() -> tuple[str, ...]:
        """Return supported manifest extensions."""
        return (".csv", ".json")

    def validate_record(self, record: Mapping[str, Any]) -> list[str]:
        """Apply validators in order and return issue codes."""
        return [validator.code for validator in self.validators
                if not validator.validate(record)]

    def iter_records(self, input_path: str | Path) -> Iterator[dict[str, Any]]:
        """Yield rows from manifests recursively."""
        for manifest in discover_manifests(Path(input_path)):
            yield from iter_manifest_records(manifest)

    def audit(self, input_path: str | Path,
              output_path: str | Path | None = None) -> dict[str, Any]:
        """Audit manifests and optionally save a JSON report."""
        results: list[tuple[str, str, bool, list[str]]] = []
        try:
            for row in self.iter_records(input_path):
                issues = self.validate_record(row)
                results.append((
                    str(row.get("filename") or ""),
                    str(row.get("module_code") or ""),
                    not issues,
                    issues,
                ))
                self.processed_count += 1
        except (OSError, InvalidRowError):
            LOGGER.exception("Class-based audit failed")
            raise
        else:
            report = build_report(results)
            if output_path is not None:
                write_report(report, Path(output_path))
            return report
        finally:
            LOGGER.debug("Class-based audit finished; processed=%d",
                         self.processed_count)
