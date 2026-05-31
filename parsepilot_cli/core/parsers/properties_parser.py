"""Java Properties file parser.

Parses Java .properties files with support for escape sequences,
multi-line values, and various encoding conventions.
"""

import re
from typing import Any, Dict, List, Optional

from parsepilot_cli.core.parser import BaseParser, register_parser


@register_parser("properties", [".properties"])
class PropertiesParser(BaseParser):
    """Parser for Java .properties files.

    Supports:
        - key=value pairs
        - key:value pairs
        - key value pairs (whitespace separator)
        - Escape sequences (\\n, \\t, \\r, \\\\, \\uXXXX, \\=, \\:, \\ )
        - Multi-line values (trailing backslash)
        - Comments (# or ! prefix)
        - Blank lines
    """

    # Escape sequence mappings
    ESCAPE_MAP = {
        "n": "\n",
        "t": "\t",
        "r": "\r",
        "\\": "\\",
        "=": "=",
        ":": ":",
        " ": " ",
    }

    def parse(self, content: str) -> Dict[str, Any]:
        """Parse Java properties content into a dictionary.

        Args:
            content: Properties file content.

        Returns:
            Dictionary of property keys to values, plus metadata.
        """
        content = content.strip()
        if not content:
            return {"properties": {}, "count": 0}

        properties: Dict[str, str] = {}
        lines = content.split("\n")
        i = 0

        while i < len(lines):
            line = lines[i]

            # Skip empty lines and comments
            stripped = line.strip()
            if not stripped or stripped.startswith("#") or stripped.startswith("!"):
                i += 1
                continue

            # Read logical line (handle multi-line with trailing backslash)
            logical_line = line.rstrip()
            while logical_line.endswith("\\") and i + 1 < len(lines):
                # Remove trailing backslash and append next line
                logical_line = logical_line[:-1] + lines[i + 1].lstrip()
                i += 1

            # Parse key-value
            key, value = self._parse_property_line(logical_line)
            if key is not None:
                properties[key] = value

            i += 1

        return {
            "properties": properties,
            "count": len(properties),
        }

    def _parse_property_line(self, line: str) -> tuple:
        """Parse a single logical property line.

        Args:
            line: The logical line (may span multiple physical lines).

        Returns:
            Tuple of (key, value), or (None, None) if not parseable.
        """
        # Find the separator (=, :, or whitespace)
        key_chars: List[str] = []
        i = 0

        # Skip leading whitespace
        while i < len(line) and line[i] in (" ", "\t"):
            i += 1

        # Read key (handle escaped characters)
        while i < len(line):
            c = line[i]

            if c == "\\" and i + 1 < len(line):
                next_c = line[i + 1]
                if next_c in self.ESCAPE_MAP:
                    key_chars.append(self.ESCAPE_MAP[next_c])
                    i += 2
                    continue
                elif next_c == "u" and i + 5 < len(line):
                    try:
                        code = int(line[i + 2: i + 6], 16)
                        key_chars.append(chr(code))
                        i += 6
                        continue
                    except ValueError:
                        pass

            if c in ("=", ":") or c in (" ", "\t"):
                break

            key_chars.append(c)
            i += 1

        key = "".join(key_chars)

        if not key:
            return None, None

        # Skip separator
        while i < len(line) and line[i] in ("=", ":", " ", "\t"):
            i += 1

        # Read value
        value = self._unescape(line[i:])

        return key, value

    def _unescape(self, value: str) -> str:
        """Process escape sequences in a property value.

        Args:
            value: The value string with escape sequences.

        Returns:
            Unescaped value string.
        """
        result: List[str] = []
        i = 0

        while i < len(value):
            c = value[i]

            if c == "\\" and i + 1 < len(value):
                next_c = value[i + 1]
                if next_c in self.ESCAPE_MAP:
                    result.append(self.ESCAPE_MAP[next_c])
                    i += 2
                    continue
                elif next_c == "u" and i + 5 < len(value):
                    try:
                        code = int(value[i + 2: i + 6], 16)
                        result.append(chr(code))
                        i += 6
                        continue
                    except ValueError:
                        pass

            result.append(c)
            i += 1

        return "".join(result)
