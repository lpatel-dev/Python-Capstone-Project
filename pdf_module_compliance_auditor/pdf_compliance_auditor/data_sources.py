"""Optional SQLite source for approved module codes."""
from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Iterable


class SQLiteModuleCodeSource:
    """Read the approved module-code set from a local SQLite database."""

    def __init__(self, database_path: str | Path) -> None:
        self.database_path = Path(database_path)

    def get_allowed_codes(self) -> set[str]:
        """Return codes from a table named approved_modules(module_code)."""
        with sqlite3.connect(self.database_path) as connection:
            rows = connection.execute(
                "SELECT module_code FROM approved_modules"
            ).fetchall()
        return {str(row[0]) for row in rows}
