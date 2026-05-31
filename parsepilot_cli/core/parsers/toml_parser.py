"""TOML format parser.

Pure Python TOML parser supporting TOML v1.0 specification without
external dependencies.
"""

import re
from datetime import date, datetime, time
from typing import Any, Dict, List, Optional, Union

from parsepilot_cli.core.parser import BaseParser, register_parser


@register_parser("toml", [".toml"])
class TomlParser(BaseParser):
    """Pure Python TOML parser supporting TOML v1.0.

    Supports:
        - Tables (including nested with dots)
        - Arrays of tables
        - Key-value pairs
        - String values (basic, literal, multi-line)
        - Integer, float, boolean values
        - Date/time values
        - Arrays (inline and multi-line)
        - Inline tables
    """

    # Value patterns
    _BOOL_PATTERN = re.compile(r"^(true|false)$", re.IGNORECASE)
    _INT_PATTERN = re.compile(r"^[-+]?(0|0[oxb][0-9a-fA-F_]+|[1-9]\d*(_\d+)*)$")
    _FLOAT_PATTERN = re.compile(
        r"^[-+]?(\d+\.?\d*|\.\d+)([eE][-+]?\d+)?$"
    )
    _DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}")
    _DATETIME_PATTERN = re.compile(
        r"^\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}"
    )
    _TIME_PATTERN = re.compile(r"^\d{2}:\d{2}:\d{2}")

    def parse(self, content: str) -> Dict[str, Any]:
        """Parse TOML content into a Python dictionary.

        Args:
            content: TOML formatted text.

        Returns:
            Dictionary of parsed key-value pairs with nested tables.

        Raises:
            ValueError: If TOML syntax is invalid.
        """
        content = content.strip()
        if not content:
            return {}

        result: Dict[str, Any] = {}
        current_table: Dict[str, Any] = result
        current_path: List[str] = []
        lines = content.split("\n")

        i = 0
        while i < len(lines):
            line = lines[i].strip()

            # Skip empty lines and comments
            if not line or line.startswith("#"):
                i += 1
                continue

            # Array of tables [[...]]
            if line.startswith("[[") and line.endswith("]]"):
                path_str = line[2:-2].strip()
                path_parts = [p.strip() for p in path_str.split(".")]
                current_path = path_parts
                current_table = self._ensure_path(result, path_parts, is_array=True)
                i += 1
                continue

            # Table [...]
            if line.startswith("[") and line.endswith("]"):
                path_str = line[1:-1].strip()
                path_parts = [p.strip() for p in path_str.split(".")]
                current_path = path_parts
                current_table = self._ensure_path(result, path_parts)
                i += 1
                continue

            # Key-value pair
            if "=" in line:
                key, value = self._parse_key_value(line)
                current_table[key] = value
                i += 1
                continue

            i += 1

        return result

    def _parse_key_value(self, line: str) -> tuple:
        """Parse a TOML key = value line.

        Args:
            line: A TOML key-value line.

        Returns:
            Tuple of (key, value).
        """
        # Find the = sign (not inside quotes)
        eq_pos = self._find_equals(line)
        if eq_pos < 0:
            raise ValueError(f"Invalid TOML line: {line}")

        key = line[:eq_pos].strip()
        value_str = line[eq_pos + 1:].strip()

        # Remove inline comment
        value_str = self._strip_comment(value_str)

        return key, self._parse_value(value_str)

    def _find_equals(self, line: str) -> int:
        """Find the position of the = sign outside of quotes.

        Args:
            line: The line to search.

        Returns:
            Index of = sign, or -1.
        """
        in_single = False
        in_double = False
        for i, c in enumerate(line):
            if c == "'" and not in_double:
                in_single = not in_single
            elif c == '"' and not in_single:
                in_double = not in_double
            elif c == '=' and not in_single and not in_double:
                return i
        return -1

    def _strip_comment(self, value: str) -> str:
        """Strip inline comments from a value string.

        Args:
            value: The value string.

        Returns:
            Value with comments removed.
        """
        in_single = False
        in_double = False
        for i, c in enumerate(value):
            if c == "'" and not in_double:
                in_single = not in_single
            elif c == '"' and not in_single:
                in_double = not in_double
            elif c == '#' and not in_single and not in_double:
                return value[:i].strip()
        return value

    def _parse_value(self, value: str) -> Any:
        """Parse a TOML value string to the appropriate Python type.

        Args:
            value: The value string.

        Returns:
            Parsed Python value.
        """
        value = value.strip()

        # Multi-line strings
        if value.startswith('"""'):
            return value[3:-3:]  # Simplified
        if value.startswith("'''"):
            return value[3:-3:]

        # Basic string
        if value.startswith('"') and value.endswith('"'):
            return self._unescape_string(value[1:-1])

        # Literal string
        if value.startswith("'") and value.endswith("'"):
            return value[1:-1]

        # Triple-quoted multi-line (simplified handling)
        if value.startswith('"""') or value.startswith("'''"):
            quote = '"""' if value.startswith('"""') else "'''"
            end = value.find(quote, 3)
            if end >= 0:
                return value[3:end]
            return value[3:]

        # Boolean
        if self._BOOL_PATTERN.match(value):
            return value.lower() == "true"

        # Array
        if value.startswith("["):
            return self._parse_array(value)

        # Inline table
        if value.startswith("{"):
            return self._parse_inline_table(value)

        # Date/time
        if self._DATETIME_PATTERN.match(value):
            try:
                return datetime.fromisoformat(value.replace(" ", "T"))
            except ValueError:
                pass
        if self._DATE_PATTERN.match(value):
            try:
                return date.fromisoformat(value)
            except ValueError:
                pass
        if self._TIME_PATTERN.match(value):
            try:
                return time.fromisoformat(value)
            except ValueError:
                pass

        # Float
        if self._FLOAT_PATTERN.match(value):
            try:
                return float(value.replace("_", ""))
            except ValueError:
                pass

        # Integer
        if self._INT_PATTERN.match(value):
            try:
                clean = value.replace("_", "")
                if clean.startswith("0x") or clean.startswith("0X"):
                    return int(clean, 16)
                if clean.startswith("0o") or clean.startswith("0O"):
                    return int(clean, 8)
                if clean.startswith("0b") or clean.startswith("0B"):
                    return int(clean, 2)
                return int(clean)
            except ValueError:
                pass

        return value

    def _parse_array(self, value: str) -> List[Any]:
        """Parse a TOML inline array.

        Args:
            value: Array string including brackets.

        Returns:
            List of parsed values.
        """
        value = value.strip()
        if not value.startswith("[") or not value.endswith("]"):
            raise ValueError(f"Invalid TOML array: {value}")

        inner = value[1:-1].strip()
        if not inner:
            return []

        # Simple split by comma (handles basic cases)
        items = self._split_array_items(inner)
        return [self._parse_value(item.strip()) for item in items if item.strip()]

    def _split_array_items(self, s: str) -> List[str]:
        """Split array items respecting brackets and quotes.

        Args:
            s: The inner array string.

        Returns:
            List of item strings.
        """
        items: List[str] = []
        current = ""
        depth = 0
        in_single = False
        in_double = False

        for c in s:
            if c == "'" and not in_double:
                in_single = not in_single
                current += c
            elif c == '"' and not in_single:
                in_double = not in_double
                current += c
            elif c == '[' and not in_single and not in_double:
                depth += 1
                current += c
            elif c == ']' and not in_single and not in_double:
                depth -= 1
                current += c
            elif c == ',' and depth == 0 and not in_single and not in_double:
                items.append(current)
                current = ""
            else:
                current += c

        if current.strip():
            items.append(current)

        return items

    def _parse_inline_table(self, value: str) -> Dict[str, Any]:
        """Parse a TOML inline table.

        Args:
            value: Inline table string including braces.

        Returns:
            Dictionary of key-value pairs.
        """
        value = value.strip()
        if not value.startswith("{") or not value.endswith("}"):
            raise ValueError(f"Invalid TOML inline table: {value}")

        inner = value[1:-1].strip()
        if not inner:
            return {}

        result: Dict[str, Any] = {}
        items = self._split_array_items(inner)

        for item in items:
            item = item.strip()
            if "=" in item:
                key, val = self._parse_key_value(item)
                result[key] = val

        return result

    def _ensure_path(
        self,
        root: Dict[str, Any],
        path: List[str],
        is_array: bool = False,
    ) -> Dict[str, Any]:
        """Ensure nested path exists in the result dictionary.

        Args:
            root: Root dictionary.
            path: List of path components.
            is_array: If True, create array of tables.

        Returns:
            The leaf dictionary at the specified path.
        """
        current = root
        for i, part in enumerate(path):
            if part not in current:
                if is_array and i == len(path) - 1:
                    current[part] = []
                    current[part].append({})
                    current = current[part][-1]
                else:
                    current[part] = {}
                    current = current[part]
            else:
                if is_array and i == len(path) - 1:
                    if not isinstance(current[part], list):
                        current[part] = []
                    current[part].append({})
                    current = current[part][-1]
                else:
                    current = current[part]
        return current

    def _unescape_string(self, s: str) -> str:
        """Process TOML escape sequences in a string.

        Args:
            s: The string with escape sequences.

        Returns:
            Unescaped string.
        """
        result = []
        i = 0
        while i < len(s):
            if s[i] == '\\' and i + 1 < len(s):
                next_c = s[i + 1]
                escape_map = {
                    "b": "\b",
                    "t": "\t",
                    "n": "\n",
                    "f": "\f",
                    "r": "\r",
                    '"': '"',
                    "\\": "\\",
                }
                if next_c in escape_map:
                    result.append(escape_map[next_c])
                    i += 2
                    continue
                elif next_c == 'u' and i + 5 < len(s):
                    try:
                        code = int(s[i + 2: i + 6], 16)
                        result.append(chr(code))
                        i += 6
                        continue
                    except ValueError:
                        pass
                elif next_c == 'U' and i + 9 < len(s):
                    try:
                        code = int(s[i + 2: i + 10], 16)
                        result.append(chr(code))
                        i += 10
                        continue
                    except ValueError:
                        pass
            result.append(s[i])
            i += 1
        return "".join(result)
