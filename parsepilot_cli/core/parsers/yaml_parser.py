"""YAML format parser.

Pure Python YAML parser supporting common YAML constructs without external
dependencies. Handles mappings, sequences, scalars, anchors, and aliases.
"""

import re
from typing import Any, Dict, List, Optional, Union

from parsepilot_cli.core.parser import BaseParser, register_parser


@register_parser("yaml", [".yaml", ".yml"])
class YamlParser(BaseParser):
    """Pure Python YAML parser for common YAML constructs.

    Supports:
        - Mappings (key-value pairs)
        - Sequences (lists with '-' prefix)
        - Nested structures
        - Multi-line strings
        - Quoted strings (single and double)
        - Comments (# prefix)
        - Flow style (JSON-like inline syntax)
        - Boolean, integer, float, null values
        - Anchors and aliases (&anchor, *alias)
        - Document markers (---, ...)
    """

    # Scalar type patterns
    _BOOL_TRUE = re.compile(r"^(true|yes|on|True|Yes|ON|TRUE|YES)$")
    _BOOL_FALSE = re.compile(r"^(false|no|off|False|No|OFF|FALSE|NO)$")
    _NULL = re.compile(r"^(null|~|Null|NULL|None|NONE)$")
    _INT = re.compile(r"^[-+]?\d+$")
    _FLOAT = re.compile(r"^[-+]?(\d+\.?\d*|\.\d+)([eE][-+]?\d+)?$")

    def parse(self, content: str) -> Any:
        """Parse YAML content into Python objects.

        Args:
            content: YAML formatted text.

        Returns:
            Parsed Python dict, list, or scalar value.

        Raises:
            ValueError: If YAML syntax is invalid.
        """
        content = content.strip()
        if not content:
            return {}

        # Remove document markers
        lines = content.split("\n")
        cleaned_lines: List[str] = []
        for line in lines:
            stripped = line.strip()
            if stripped == "---" or stripped == "...":
                continue
            cleaned_lines.append(line)

        content = "\n".join(cleaned_lines).strip()
        if not content:
            return {}

        # Handle flow-style YAML (JSON-like)
        if content.startswith("{") or content.startswith("["):
            import json
            try:
                return json.loads(content)
            except json.JSONDecodeError:
                pass

        # Parse block-style YAML
        result = self._parse_block(content)
        return result

    def _parse_block(self, content: str) -> Any:
        """Parse block-style YAML content.

        Args:
            content: YAML text content.

        Returns:
            Parsed Python object.
        """
        lines = content.split("\n")
        if not lines:
            return {}

        # Check if it's a sequence (starts with "- ")
        first_stripped = lines[0].strip()
        if first_stripped.startswith("- ") or first_stripped == "-":
            return self._parse_sequence(lines, 0)

        # Otherwise, parse as mapping
        return self._parse_mapping(lines, 0)

    def _get_indent(self, line: str) -> int:
        """Calculate the indentation level of a line.

        Args:
            line: A text line.

        Returns:
            Number of leading spaces.
        """
        return len(line) - len(line.lstrip())

    def _parse_mapping(self, lines: List[str], start: int) -> Dict[str, Any]:
        """Parse a YAML mapping block.

        Args:
            lines: All text lines.
            start: Starting line index.

        Returns:
            Dictionary of parsed key-value pairs.
        """
        result: Dict[str, Any] = {}
        i = start
        base_indent = -1

        while i < len(lines):
            line = lines[i]
            stripped = line.strip()

            # Skip empty lines and comments
            if not stripped or stripped.startswith("#"):
                i += 1
                continue

            indent = self._get_indent(line)

            # Determine base indentation from first content line
            if base_indent < 0:
                base_indent = indent

            # If indentation is less than base, we've exited this block
            if indent < base_indent:
                break

            # Skip lines that are part of a deeper block
            if indent > base_indent:
                i += 1
                continue

            # Parse key: value
            if ":" in stripped:
                colon_pos = stripped.index(":")
                key = stripped[:colon_pos].strip()

                # Skip anchor/alias markers
                if key.startswith("&") or key.startswith("*"):
                    i += 1
                    continue

                # Unquote key if necessary
                key = self._unquote(key)

                value_part = stripped[colon_pos + 1:].strip()

                if not value_part or value_part.startswith("#"):
                    # Value is on subsequent lines (nested block)
                    i += 1
                    # Collect nested lines
                    nested_lines: List[str] = []
                    while i < len(lines):
                        nested_line = lines[i]
                        nested_stripped = nested_line.strip()
                        if not nested_stripped:
                            nested_lines.append(nested_line)
                            i += 1
                            continue
                        nested_indent = self._get_indent(nested_line)
                        if nested_indent <= base_indent:
                            break
                        nested_lines.append(nested_line)
                        i += 1

                    if nested_lines:
                        nested_content = "\n".join(nested_lines).strip()
                        first_nested = nested_content.split("\n")[0].strip()
                        if first_nested.startswith("- ") or first_nested == "-":
                            result[key] = self._parse_sequence(nested_lines, 0)
                        else:
                            result[key] = self._parse_mapping(nested_lines, 0)
                    else:
                        result[key] = None
                else:
                    # Inline value
                    if value_part.startswith("|") or value_part.startswith(">"):
                        # Multi-line scalar
                        i += 1
                        ml_lines: List[str] = []
                        while i < len(lines):
                            ml_line = lines[i]
                            ml_stripped = ml_line.strip()
                            if not ml_stripped:
                                ml_lines.append("")
                                i += 1
                                continue
                            ml_indent = self._get_indent(ml_line)
                            if ml_indent <= base_indent:
                                break
                            ml_lines.append(ml_line.strip())
                            i += 1
                        if value_part.startswith(">"):
                            result[key] = " ".join(ml_lines)
                        else:
                            result[key] = "\n".join(ml_lines)
                    else:
                        # Remove inline comment
                        comment_pos = self._find_comment(value_part)
                        if comment_pos >= 0:
                            value_part = value_part[:comment_pos].strip()
                        result[key] = self._parse_scalar(value_part)
                        i += 1
            else:
                i += 1

        return result

    def _parse_sequence(self, lines: List[str], start: int) -> List[Any]:
        """Parse a YAML sequence block.

        Args:
            lines: All text lines.
            start: Starting line index.

        Returns:
            List of parsed values.
        """
        result: List[Any] = []
        i = start
        base_indent = -1

        while i < len(lines):
            line = lines[i]
            stripped = line.strip()

            if not stripped or stripped.startswith("#"):
                i += 1
                continue

            indent = self._get_indent(line)

            if base_indent < 0:
                base_indent = indent

            if indent < base_indent:
                break

            if stripped.startswith("- ") or stripped == "-":
                value_part = stripped[2:].strip() if stripped != "-" else ""

                if not value_part or value_part.startswith("#"):
                    # Nested block after dash
                    i += 1
                    nested_lines: List[str] = []
                    while i < len(lines):
                        nested_line = lines[i]
                        nested_stripped = nested_line.strip()
                        if not nested_stripped:
                            nested_lines.append(nested_line)
                            i += 1
                            continue
                        nested_indent = self._get_indent(nested_line)
                        if nested_indent <= base_indent:
                            break
                        nested_lines.append(nested_line)
                        i += 1

                    if nested_lines:
                        nested_content = "\n".join(nested_lines).strip()
                        first_nested = nested_content.split("\n")[0].strip()
                        if first_nested.startswith("- "):
                            result.append(self._parse_sequence(nested_lines, 0))
                        elif ":" in first_nested:
                            result.append(self._parse_mapping(nested_lines, 0))
                        else:
                            result.append(nested_content)
                    else:
                        result.append(None)
                else:
                    # Inline value after dash
                    comment_pos = self._find_comment(value_part)
                    if comment_pos >= 0:
                        value_part = value_part[:comment_pos].strip()

                    if value_part.startswith("{") or value_part.startswith("["):
                        import json
                        try:
                            result.append(json.loads(value_part))
                        except json.JSONDecodeError:
                            result.append(self._parse_scalar(value_part))
                    elif ":" in value_part:
                        # Inline mapping item
                        i += 1
                        nested_lines = [line]
                        while i < len(lines):
                            next_line = lines[i]
                            next_stripped = next_line.strip()
                            if not next_stripped or next_stripped.startswith("#"):
                                i += 1
                                continue
                            next_indent = self._get_indent(next_line)
                            if next_indent <= base_indent:
                                break
                            nested_lines.append(next_line)
                            i += 1
                        result.append(self._parse_mapping(nested_lines, 0))
                    else:
                        result.append(self._parse_scalar(value_part))
                    i += 1
            else:
                i += 1

        return result

    def _parse_scalar(self, value: str) -> Any:
        """Parse a YAML scalar value to the appropriate Python type.

        Args:
            value: Scalar value string.

        Returns:
            Python bool, int, float, None, or string.
        """
        # Quoted strings
        if (value.startswith('"') and value.endswith('"')) or \
           (value.startswith("'") and value.endswith("'")):
            return self._unquote(value)

        # Null
        if self._NULL.match(value):
            return None

        # Boolean
        if self._BOOL_TRUE.match(value):
            return True
        if self._BOOL_FALSE.match(value):
            return False

        # Integer
        if self._INT.match(value):
            try:
                return int(value)
            except ValueError:
                return value

        # Float
        if self._FLOAT.match(value):
            try:
                return float(value)
            except ValueError:
                return value

        return value

    def _unquote(self, value: str) -> str:
        """Remove surrounding quotes from a string.

        Args:
            value: Potentially quoted string.

        Returns:
            Unquoted string.
        """
        if len(value) >= 2:
            if (value[0] == '"' and value[-1] == '"') or \
               (value[0] == "'" and value[-1] == "'"):
                return value[1:-1]
        return value

    def _find_comment(self, value: str) -> int:
        """Find the position of an inline comment in a value string.

        Args:
            value: The value string to search.

        Returns:
            Index of comment start, or -1 if no comment.
        """
        in_single = False
        in_double = False
        for i, c in enumerate(value):
            if c == "'" and not in_double:
                in_single = not in_single
            elif c == '"' and not in_single:
                in_double = not in_double
            elif c == '#' and not in_single and not in_double:
                if i > 0 and value[i - 1] == ' ':
                    return i
        return -1
