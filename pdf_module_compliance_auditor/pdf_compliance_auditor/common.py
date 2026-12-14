"""Shared models, parsing helpers, exceptions, and report aggregation."""
from __future__ import annotations

import csv
import json
import logging
import re
from pathlib import Path
from typing import Any, Callable, Iterable, Iterator, Mapping, Sequence
from functools import reduce

LOGGER = logging.getLogger(__name__)
REQUIRED_FIELDS = (
    "filename", "module_code", "page_count", "file_size_kb",
    "has_toc", "has_images", "author", "status",
)
ALLOWED_STATUSES = {"draft", "review", "final"}
MODULE_CODE_PATTERN = re.compile(r"^[A-Z]{2,4}-\d{3}$")


class AuditorError(Exception):
    """Base exception for expected auditor failures."""


class MissingManifestError(AuditorError):
    """Raised when a manifest path does not exist."""


class InvalidRowError(AuditorError):
    """Raised when a manifest row has an invalid structure."""


class EmptyManifestError(AuditorError):
    """Raised when a manifest contains no records."""


class InvalidManifestFormatError(AuditorError):
    """Raised when a manifest extension or document format is unsupported."""


def parse_bool(value: Any) -> bool:
    """Parse a strict true/false value; reject ambiguous strings."""
    if isinstance(value, bool):
        return value
    normalized = str(value).strip().lower()
    if normalized == "true":
        return True
    if normalized == "false":
        return False
    raise ValueError("expected 'true' or 'false'")


def normalize_record(record: Mapping[str, Any]) -> dict[str, Any]:
    """Return a record with stripped strings and canonical field names."""
    return {
        field: record.get(field).strip() if isinstance(record.get(field), str)
        else record.get(field)
        for field in REQUIRED_FIELDS
    }


def iter_manifest_records(path: Path) -> Iterator[dict[str, Any]]:
    """Yield records from one CSV or JSON manifest."""
    suffix = path.suffix.lower()
    try:
        if suffix == ".csv":
            with path.open("r", encoding="utf-8-sig", newline="") as stream:
                reader = csv.DictReader(stream)
                if reader.fieldnames is None:
                    return
                missing = set(REQUIRED_FIELDS) - set(reader.fieldnames)
                if missing:
                    raise InvalidRowError(
                        f"{path.name}: missing CSV headers: {', '.join(sorted(missing))}"
                    )
                for line_number, row in enumerate(reader, start=2):
                    if None in row or any(row.get(key) is None for key in REQUIRED_FIELDS):
                        raise InvalidRowError(
                            f"{path.name}: malformed row at line {line_number}"
                        )
                    yield normalize_record(row)
        elif suffix == ".json":
            with path.open("r", encoding="utf-8") as stream:
                payload = json.load(stream)
            if not isinstance(payload, list):
                raise InvalidRowError(f"{path.name}: JSON root must be a list")
            for index, row in enumerate(payload, start=1):
                if not isinstance(row, dict) or not set(REQUIRED_FIELDS).issubset(row):
                    raise InvalidRowError(
                        f"{path.name}: malformed JSON record at index {index}"
                    )
                yield normalize_record(row)
        else:
            raise InvalidManifestFormatError(f"unsupported manifest: {path.name}")
    except FileNotFoundError as exc:
        raise MissingManifestError(str(path)) from exc
    except PermissionError:
        LOGGER.exception("Permission denied reading %s", path)
        raise
    except json.JSONDecodeError as exc:
        raise InvalidRowError(f"{path.name}: malformed JSON: {exc}") from exc


def discover_manifests(path: Path) -> Iterator[Path]:
    """Recursively discover CSV and JSON manifests in deterministic order."""
    if not path.exists():
        raise MissingManifestError(str(path))
    if path.is_file():
        if path.suffix.lower() not in {".csv", ".json"}:
            raise InvalidManifestFormatError(f"unsupported manifest: {path.name}")
        yield path
        return
    for candidate in sorted(path.rglob("*")):
        if candidate.is_file() and candidate.suffix.lower() in {".csv", ".json"}:
            yield candidate


def build_report(records: Sequence[tuple[str, str, bool, list[str]]]) -> dict[str, Any]:
    """Aggregate (filename, module, compliant, issues) tuples into report fields."""
    total = len(records)
    compliant_records = list(filter(lambda item: item[2], records))
    compliant = len(list(map(lambda item: item[0], compliant_records)))
    issues = {name: problems for name, _, valid, problems in records if not valid}
    module_groups: dict[str, list[bool]] = {}
    for _, module, valid, _ in records:
        module_groups.setdefault(module or "UNKNOWN", []).append(valid)
    rates = {
        module: round(sum(values) / len(values) * 100, 2)
        for module, values in module_groups.items()
    }
    # reduce is used explicitly to keep the aggregation exercise visible.
    compliant_total = reduce(lambda count, item: count + int(item[2]), records, 0)
    return {
        "total_files": total,
        "compliant_count": compliant_total,
        "non_compliant_count": total - compliant_total,
        "compliance_rate": round(compliant_total / total * 100, 2) if total else 0.0,
        "issues_by_file": issues,
        "summary_by_module": rates,
    }


def write_report(report: Mapping[str, Any], output_path: Path) -> None:
    """Write a formatted JSON report, creating parent directories if needed."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as stream:
        json.dump(report, stream, indent=4)
        stream.write("\\n")


def logged_timing(func: Callable[..., Any]) -> Callable[..., Any]:
    """Decorator that logs execution duration and re-raises failures."""
    import functools
    import time

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        started = time.perf_counter()
        try:
            result = func(*args, **kwargs)
        except Exception:
            LOGGER.exception("%s failed", func.__name__)
            raise
        else:
            return result
        finally:
            LOGGER.info("%s completed in %.4fs", func.__name__,
                        time.perf_counter() - started)
    return wrapper
