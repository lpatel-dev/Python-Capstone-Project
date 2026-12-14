# PDF Module Compliance Auditor

A Python 3.10+ capstone application for auditing CSV/JSON metadata manifests for PDF course modules. It does **not** open or parse PDF contents; it validates the supplied metadata only.

## 1. Features

- Reads CSV and JSON-list manifests.
- Recursively discovers manifests when the input is a directory.
- Applies configurable validation rules and reports issue codes per non-compliant file.
- Writes a formatted JSON summary with overall and per-module compliance rates.
- Includes equivalent functional and object-oriented implementations.
- Logs failures to stderr when run through the CLI.
- Optional thread-pool processing of multiple manifest files and an SQLite approved-code source.

## 2. Project structure

```text
pdf_module_compliance_auditor/
├── pdf_compliance_auditor/
│   ├── __init__.py
│   ├── common.py
│   ├── function_based.py
│   ├── class_based.py
│   ├── data_sources.py
│   └── cli.py
├── tests/
│   ├── __init__.py
│   └── test_auditors.py
├── sample_manifest.csv
├── sample_manifest.json
├── README.md
└── requirements.txt
```

## 3. Requirements and setup

Python 3.10 or newer. The core project uses only the Python standard library, so no third-party packages are required.

```bash
python -m venv .venv
source .venv/bin/activate       # Linux/macOS
# .venv\Scripts\activate        # Windows
python -m unittest discover -v
```

## 4. Run the application

From this directory:

```bash
# Functional implementation
python -m pdf_compliance_auditor.cli sample_manifest.csv -o report.json

# Object-oriented implementation
python -m pdf_compliance_auditor.cli sample_manifest.json \
  --implementation class -o report.json

# Recursively audit a directory, using a thread pool for its manifests
python -m pdf_compliance_auditor.cli ./manifests --workers 4 -o report.json
```

You can also call either implementation from Python:

```python
from pdf_compliance_auditor.function_based import audit
from pdf_compliance_auditor.class_based import PDFComplianceAuditor

report_a = audit("sample_manifest.csv", "function_report.json")
report_b = PDFComplianceAuditor.default().audit(
    "sample_manifest.csv", "class_report.json"
)
```

## 5. Input format

CSV headers, in any order:

`filename,module_code,page_count,file_size_kb,has_toc,has_images,author,status`

JSON input is a list of objects with those same keys. Boolean metadata accepts actual JSON booleans or the strings `true` and `false` (case-insensitive). Numeric values may be represented as strings in CSV.

## 6. Validation rules and issue codes

| Rule | Issue code |
|---|---|
| Non-empty filename ending in `.pdf` | `INVALID_FILENAME` |
| Module code matches `[A-Z]{2,4}-\d{3}` | `INVALID_MODULE_CODE` |
| Positive integer page count | `INVALID_PAGE_COUNT` |
| Positive numeric file size | `INVALID_FILE_SIZE` |
| `has_toc` is true/false | `INVALID_HAS_TOC` |
| `has_images` is true/false | `INVALID_HAS_IMAGES` |
| Status is draft/review/final | `INVALID_STATUS` |
| Author is non-empty | `MISSING_AUTHOR` |

A record is compliant only if it has no issue codes. Empty manifests produce a valid zero-count report (rather than crashing). Malformed row structure, unsupported formats, missing files, and permission errors are raised/logged for the caller or CLI.

## 7. Output format

The report contains:

- `total_files`: number of manifest records audited (not the number of physical PDF files).
- `compliant_count` and `non_compliant_count`
- `compliance_rate`: percentage from 0 to 100, rounded to two decimals.
- `issues_by_file`: only non-compliant records, keyed by filename.
- `summary_by_module`: percentage compliant for each module code.

If duplicate filenames occur, the dictionary key is overwritten by the later record; use unique filenames if every issue entry must remain distinct.

## 8. Design comparison

**Function-based design:** validation and I/O are separated into small functions. Closures create reusable configurable validators, `map`/`filter`/`reduce` and comprehensions support transformations and aggregation, generators stream manifest rows, and a decorator logs timing. This design is direct and easy to test in isolation.

**Class-based design:** a `Validator` base class defines a common interface; subclasses implement individual rules. `PDFComplianceAuditor` owns the validator pipeline and processing state. This makes adding or replacing rules extensible and groups related behavior, at the cost of more objects and boilerplate.

Both designs use the same shared parsing/reporting helpers and are intended to produce identical reports for the same input.

## 9. Optional extensions

### Concurrent processing

`--workers N` enables `ThreadPoolExecutor` when the input is a directory. Each manifest is processed independently, then the reports are combined; per-module rates are recomputed from rows so repeated module codes are weighted by record count. For very large workloads, a process pool could be benchmarked; for these small I/O-bound manifest files, threads are a reasonable starting point.

### SQLite approved module codes

`SQLiteModuleCodeSource` in `data_sources.py` reads codes from a SQLite table:

```sql
CREATE TABLE approved_modules (module_code TEXT PRIMARY KEY);
INSERT INTO approved_modules VALUES ('PY-001');
```

```python
from pdf_compliance_auditor.data_sources import SQLiteModuleCodeSource
approved = SQLiteModuleCodeSource("modules.db").get_allowed_codes()
```

The optional source is provided as an extension point; the default compliance rules use the required regex pattern and do not require a database.

## 10. Error handling notes

`MissingManifestError`, `InvalidRowError`, and `InvalidManifestFormatError` distinguish expected input failures. Permission and other OS errors are logged and propagated. The shared reader uses context managers and handles JSON decoding errors. The functional implementation's timing decorator logs completion even when an exception occurs. The CLI configures logging to stderr.

## 11. Deliverable checklist

- [x] Package-style source layout
- [x] Functional and class-based implementations
- [x] CSV and JSON sample manifests
- [x] Unit tests for both implementations
- [x] README with run instructions and design comparison
- [x] Type hints and docstrings on public APIs
- [x] PEP 8-oriented formatting
- [x] Standard-library-only dependency set
- [x] Recursive discovery and optional concurrency/SQLite extension
