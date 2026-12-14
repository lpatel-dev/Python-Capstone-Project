from __future__ import annotations

import argparse
import json
import logging
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from .function_based import audit as function_audit
from .class_based import PDFComplianceAuditor
from .common import discover_manifests, write_report

LOGGER = logging.getLogger(__name__)


def main() -> None:
    """Parse command-line arguments and run the selected implementation."""
    parser = argparse.ArgumentParser(description="Audit PDF module manifests.")
    parser.add_argument("input", help="CSV/JSON manifest file or directory")
    parser.add_argument("-o", "--output", default="compliance_report.json")
    parser.add_argument("--implementation", choices=("function", "class"),
                        default="function")
    parser.add_argument("--workers", type=int, default=1,
                        help="Process multiple discovered manifests concurrently.")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, stream=__import__("sys").stderr,
                        format="%(levelname)s: %(message)s")
    source = Path(args.input)
    if args.workers > 1 and source.is_dir():
        manifests = list(discover_manifests(source))
        worker = (function_audit if args.implementation == "function"
                  else PDFComplianceAuditor.default().audit)
        with ThreadPoolExecutor(max_workers=args.workers) as executor:
            reports = list(executor.map(worker, manifests))
        # Combine per-manifest summaries without losing filenames/issues.
        combined: dict[str, Any] = {
            "total_files": 0, "compliant_count": 0, "non_compliant_count": 0,
            "compliance_rate": 0.0, "issues_by_file": {}, "summary_by_module": {},
        }
        module_totals: dict[str, list[float]] = {}
        for report in reports:
            for key in ("total_files", "compliant_count", "non_compliant_count"):
                combined[key] += report[key]
            combined["issues_by_file"].update(report["issues_by_file"])
            # Module rates are weighted by each manifest's module record counts.
            # For exact weighted aggregation, process the manifests sequentially
            # when combining identical module codes across files.
            for module, rate in report["summary_by_module"].items():
                module_totals.setdefault(module, []).append(rate)
        total = combined["total_files"]
        combined["compliance_rate"] = round(
            combined["compliant_count"] / total * 100, 2) if total else 0.0
        # Recompute per-module rates from raw rows so modules appearing in
        # multiple manifests are weighted by their actual record counts.
        from .common import iter_manifest_records
        from .function_based import validate_record
        module_counts: dict[str, list[int]] = {}
        for manifest in manifests:
            for row in iter_manifest_records(manifest):
                module = str(row.get("module_code") or "UNKNOWN")
                counts = module_counts.setdefault(module, [0, 0])
                counts[0] += 1
                counts[1] += int(not validate_record(row))
        combined["summary_by_module"] = {
            module: round(valid / total * 100, 2)
            for module, (total, valid) in module_counts.items()
        }
        write_report(combined, Path(args.output))
        print(json.dumps(combined, indent=4))
    else:
        report = (function_audit(source, args.output)
                  if args.implementation == "function"
                  else PDFComplianceAuditor.default().audit(source, args.output))
        print(json.dumps(report, indent=4))


if __name__ == "__main__":
    main()
