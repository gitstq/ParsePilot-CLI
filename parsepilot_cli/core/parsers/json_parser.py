"""JSON format parser.

Supports standard JSON and JSON Lines (JSONL) formats.
"""

import json
from typing import Any, Dict, List, Optional

from parsepilot_cli.core.parser import BaseParser, register_parser


@register_parser("json", [".json", ".jsonl", ".json5"])
class JsonParser(BaseParser):
    """Parser for JSON and JSON Lines (JSONL) files.

    Handles standard JSON objects/arrays and newline-delimited JSON streams.
    """

    def parse(self, content: str) -> Any:
        """Parse JSON content into Python objects.

        Args:
            content: JSON or JSONL formatted text.

        Returns:
            Parsed Python dict, list, or list of objects for JSONL.

        Raises:
            ValueError: If content is not valid JSON.
        """
        content = content.strip()

        if not content:
            return {}

        # Try standard JSON first
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            pass

        # Try JSON Lines format
        lines = [line.strip() for line in content.split("\n") if line.strip()]
        if not lines:
            return {}

        results: List[Any] = []
        errors: List[str] = []
        for i, line in enumerate(lines):
            try:
                results.append(json.loads(line))
            except json.JSONDecodeError as exc:
                errors.append(f"Line {i + 1}: {exc}")

        if results:
            if len(results) == 1 and not errors:
                return results[0]
            return results

        raise ValueError(f"Invalid JSON content: {'; '.join(errors)}")
