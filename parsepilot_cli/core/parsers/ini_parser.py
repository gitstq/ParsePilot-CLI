"""INI format parser.

Parses INI configuration files with sections, key-value pairs,
comments, and multi-line values.
"""

import re
from typing import Any, Dict, List, Optional

from parsepilot_cli.core.parser import BaseParser, register_parser


@register_parser("ini", [".ini", ".cfg", ".conf"])
class IniParser(BaseParser):
    """Parser for INI configuration files.

    Supports:
        - Sections ([section_name])
        - Key-value pairs (key = value)
        - Comments (; or #)
        - Multi-line values
        - Key without section (global section)
        - Inline comments
    """

    def parse(self, content: str) -> Dict[str, Any]:
        """Parse INI content into a nested dictionary.

        Args:
            content: INI formatted text.

        Returns:
            Dictionary with section names as keys and
            nested key-value dictionaries as values.
        """
        content = content.strip()
        if not content:
            return {}

        result: Dict[str, Any] = {}
        current_section: str = "default"
        result[current_section] = {}

        lines = content.split("\n")
        i = 0

        while i < len(lines):
            line = lines[i].rstrip()

            # Skip empty lines
            if not line.strip():
                i += 1
                continue

            stripped = line.strip()

            # Skip comments
            if stripped.startswith(";") or stripped.startswith("#"):
                i += 1
                continue

            # Section header
            section_match = re.match(r"^\[(.+)\]$", stripped)
            if section_match:
                current_section = section_match.group(1).strip()
                if current_section not in result:
                    result[current_section] = {}
                i += 1
                continue

            # Key-value pair
            kv_match = re.match(r"^([^=:]+)\s*[=:]\s*(.*)$", stripped)
            if kv_match:
                key = kv_match.group(1).strip()
                value = kv_match.group(2).strip()

                # Remove inline comment
                value = self._strip_comment(value)

                # Handle multi-line values (next lines starting with whitespace)
                while i + 1 < len(lines):
                    next_line = lines[i + 1]
                    if next_line and next_line[0] in (" ", "\t") and not next_line.strip().startswith((";", "#")):
                        value += "\n" + next_line.strip()
                        i += 1
                    else:
                        break

                result[current_section][key] = value

            i += 1

        # Clean up empty default section
        if "default" in result and not result["default"]:
            del result["default"]

        return result

    def _strip_comment(self, value: str) -> str:
        """Strip inline comment from a value string.

        Args:
            value: The value string.

        Returns:
            Value with comment removed.
        """
        in_quotes = False
        quote_char = ""

        for i, c in enumerate(value):
            if c in ('"', "'") and not in_quotes:
                in_quotes = True
                quote_char = c
            elif c == quote_char and in_quotes:
                in_quotes = False
            elif c in (';', '#') and not in_quotes and i > 0:
                return value[:i].strip()

        return value
