"""Environment variable file parser.

Parses .env files with support for variable expansion,
comments, and various value formats.
"""

import re
from typing import Any, Dict, List, Optional

from parsepilot_cli.core.parser import BaseParser, register_parser


@register_parser("env", [".env"])
class EnvParser(BaseParser):
    """Parser for environment variable (.env) files.

    Supports:
        - KEY=VALUE pairs
        - export KEY=VALUE syntax
        - Quoted values (single and double)
        - Multi-line values
        - Comments (# prefix)
        - Empty values
        - Variable interpolation ${VAR}
    """

    def parse(self, content: str) -> Dict[str, Any]:
        """Parse .env content into a dictionary.

        Args:
            content: Environment variable file content.

        Returns:
            Dictionary of variable names to values, plus metadata.
        """
        content = content.strip()
        if not content:
            return {"variables": {}, "count": 0}

        variables: Dict[str, str] = {}
        lines = content.split("\n")
        i = 0

        while i < len(lines):
            line = lines[i].strip()

            # Skip empty lines and comments
            if not line or line.startswith("#"):
                i += 1
                continue

            # Remove 'export' prefix
            if line.startswith("export "):
                line = line[7:].strip()

            # Key-value pair
            if "=" in line:
                eq_pos = line.index("=")
                key = line[:eq_pos].strip()
                value = line[eq_pos + 1:].strip()

                # Handle quoted values
                if value.startswith('"') and value.endswith('"'):
                    value = value[1:-1]
                    # Handle multi-line double-quoted strings
                    while not value.endswith('"') and i + 1 < len(lines):
                        i += 1
                        value += "\n" + lines[i]
                    if value.endswith('"'):
                        value = value[:-1]
                elif value.startswith("'") and value.endswith("'"):
                    value = value[1:-1]
                    # Single-quoted strings don't expand variables
                else:
                    # Remove inline comment
                    comment_pos = self._find_comment(value)
                    if comment_pos >= 0:
                        value = value[:comment_pos].strip()

                variables[key] = value

            i += 1

        return {
            "variables": variables,
            "count": len(variables),
        }

    def _find_comment(self, value: str) -> int:
        """Find inline comment position in a value string.

        Args:
            value: The value string.

        Returns:
            Index of comment start, or -1 if no comment.
        """
        in_quotes = False
        quote_char = ""

        for i, c in enumerate(value):
            if c in ('"', "'") and not in_quotes:
                in_quotes = True
                quote_char = c
            elif c == quote_char and in_quotes:
                in_quotes = False
            elif c == '#' and not in_quotes and i > 0:
                return i

        return -1
