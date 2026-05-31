"""CSV format parser.

Supports CSV, TSV (tab-separated), and PSV (pipe-separated) formats
with configurable delimiters and quoting rules.
"""

import csv
import io
from typing import Any, Dict, List, Optional

from parsepilot_cli.core.parser import BaseParser, register_parser


@register_parser("csv", [".csv", ".tsv", ".psv"])
class CsvParser(BaseParser):
    """Parser for CSV and delimited text files.

    Automatically detects delimiter (comma, tab, or pipe) and handles
    quoted fields, headers, and various edge cases.
    """

    # Delimiter detection patterns
    DELIMITERS = {
        "comma": ",",
        "tab": "\t",
        "pipe": "|",
        "semicolon": ";",
    }

    def parse(self, content: str) -> Dict[str, Any]:
        """Parse CSV/delimited content into a structured dictionary.

        Args:
            content: CSV or delimited text.

        Returns:
            Dictionary with headers, rows, and metadata.

        Raises:
            ValueError: If content cannot be parsed.
        """
        content = content.strip()
        if not content:
            return {"headers": [], "rows": [], "count": 0}

        # Detect delimiter
        delimiter = self._detect_delimiter(content)

        # Parse using csv module
        reader = csv.reader(
            io.StringIO(content),
            delimiter=delimiter,
            quoting=csv.QUOTE_MINIMAL,
            skipinitialspace=True,
        )

        rows = list(reader)
        if not rows:
            return {"headers": [], "rows": [], "count": 0}

        # First row as headers
        headers = [h.strip() for h in rows[0]]
        data_rows = rows[1:]

        # Convert to list of dicts
        dict_rows: List[Dict[str, str]] = []
        for row in data_rows:
            row_dict: Dict[str, str] = {}
            for i, header in enumerate(headers):
                row_dict[header] = row[i].strip() if i < len(row) else ""
            dict_rows.append(row_dict)

        return {
            "headers": headers,
            "rows": dict_rows,
            "count": len(dict_rows),
            "delimiter": delimiter,
            "raw_rows": data_rows,
        }

    def _detect_delimiter(self, content: str) -> str:
        """Detect the delimiter used in the content.

        Args:
            content: The CSV content.

        Returns:
            Detected delimiter character.
        """
        lines = content.split("\n")
        if len(lines) < 2:
            # Single line - check for common delimiters
            for _, delim in self.DELIMITERS.items():
                if delim in lines[0]:
                    return delim
            return ","

        first_line = lines[0]
        second_line = lines[1] if len(lines) > 1 else ""

        # Count delimiter occurrences in first two lines
        best_delim = ","
        best_count = 0
        best_consistent = False

        for _, delim in self.DELIMITERS.items():
            count1 = first_line.count(delim)
            count2 = second_line.count(delim) if second_line else 0

            if count1 > best_count or (count1 == best_count and count1 == count2 and count1 > 0):
                best_delim = delim
                best_count = count1
                best_consistent = (count1 == count2 and count1 > 0)

        # Prefer consistent delimiters
        if best_consistent:
            return best_delim

        # Fallback: check for tab first (common in TSV)
        if "\t" in first_line:
            return "\t"

        return best_delim
