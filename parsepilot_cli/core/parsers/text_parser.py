"""Plain text parser.

Handles plain text files with basic content analysis including
paragraph detection, word counting, and line statistics.
"""

import re
from typing import Any, Dict, List, Optional

from parsepilot_cli.core.parser import BaseParser, register_parser


@register_parser("text", [".txt", ".log", ".py", ".js", ".ts", ".java", ".c", ".cpp",
                          ".h", ".hpp", ".cs", ".go", ".rs", ".rb", ".php", ".sh",
                          ".bash", ".zsh", ".fish", ".ps1", ".bat", ".cmd", ".sql",
                          ".css", ".scss", ".less", ".vue", ".jsx", ".tsx", ".rst",
                          ".dockerfile", ".makefile", ".cmake"])
class TextParser(BaseParser):
    """Parser for plain text files.

    Provides content analysis including:
        - Paragraph extraction
        - Word and character counting
        - Line statistics
        - Pattern detection
    """

    def parse(self, content: str) -> Dict[str, Any]:
        """Parse plain text content and provide analysis.

        Args:
            content: Plain text content.

        Returns:
            Dictionary with text content and statistics.
        """
        if not content:
            return {"content": "", "statistics": {}}

        lines = content.split("\n")
        words = content.split()

        # Extract paragraphs (non-empty line groups)
        paragraphs: List[str] = []
        current_paragraph: List[str] = []

        for line in lines:
            if line.strip():
                current_paragraph.append(line)
            else:
                if current_paragraph:
                    paragraphs.append("\n".join(current_paragraph))
                    current_paragraph = []
        if current_paragraph:
            paragraphs.append("\n".join(current_paragraph))

        return {
            "content": content,
            "statistics": {
                "lines": len(lines),
                "words": len(words),
                "characters": len(content),
                "paragraphs": len(paragraphs),
                "non_empty_lines": sum(1 for l in lines if l.strip()),
                "avg_line_length": len(content) / max(len(lines), 1),
                "avg_word_length": sum(len(w) for w in words) / max(len(words), 1),
                "longest_line": max((len(l) for l in lines), default=0),
            },
            "paragraphs": paragraphs[:50],  # Limit to first 50 paragraphs
            "preview": content[:1000] if len(content) > 1000 else content,
        }
