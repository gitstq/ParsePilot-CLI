"""Key-Value pair file parser.

Parses simple key-value files where entries are separated by
a delimiter (colon, equals, or whitespace).
"""

import re
from typing import Any, Dict, List, Optional, Tuple

from parsepilot_cli.core.parser import BaseParser, register_parser


@register_parser("kv", [".kv"])
class KvParser(BaseParser):
    """Parser for key-value pair files.

    Supports:
        - key: value (colon separator)
        - key = value (equals separator)
        - key\tvalue (tab separator)
        - key value (space separator)
        - Comments (# prefix)
        - Blank lines
        - Quoted values
    """

    # Separator patterns (in order of precedence)
    SEPARATOR_PATTERNS: List[Tuple[str, re.Pattern]] = [
        ("colon", re.compile(r"^([^:]+):\s*(.*)$")),
        ("equals", re.compile(r"^([^=]+)=\s*(.*)$")),
        ("tab", re.compile(r"^([^\t]+)\t(.*)$")),
        ("space", re.compile(r"^(\S+)\s+(.*)$")),
    ]

    def parse(self, content: str) -> Dict[str, Any]:
        """Parse key-value content into a dictionary.

        Args:
            content: Key-value formatted text.

        Returns:
            Dictionary of keys to values, plus metadata.
        """
        content = content.strip()
        if not content:
            return {"pairs": {}, "count": 0}

        pairs: Dict[str, str] = {}
        lines = content.split("\n")

        for line in lines:
            stripped = line.strip()

            # Skip empty lines and comments
            if not stripped or stripped.startswith("#"):
                continue

            # Try each separator pattern
            for sep_name, pattern in self.SEPARATOR_PATTERNS:
                match = pattern.match(stripped)
                if match:
                    key = match.group(1).strip()
                    value = match.group(2).strip()

                    # Unquote value
                    if (value.startswith('"') and value.endswith('"')) or \
                       (value.startswith("'") and value.endswith("'")):
                        value = value[1:-1]

                    pairs[key] = value
                    break

        return {
            "pairs": pairs,
            "count": len(pairs),
        }
