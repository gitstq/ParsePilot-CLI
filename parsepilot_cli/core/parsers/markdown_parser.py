"""Markdown format parser.

Parses Markdown content and extracts structure including headings,
lists, code blocks, links, images, and other elements.
"""

import re
from typing import Any, Dict, List, Optional

from parsepilot_cli.core.parser import BaseParser, register_parser


@register_parser("markdown", [".md", ".markdown"])
class MarkdownParser(BaseParser):
    """Parser for Markdown files.

    Extracts document structure including:
        - Title (first H1)
        - Headings hierarchy
        - Lists (ordered and unordered)
        - Code blocks (fenced and inline)
        - Links and images
        - Blockquotes
        - Tables
        - Horizontal rules
        - Paragraphs
    """

    # Patterns
    _FENCED_CODE_RE = re.compile(r"```(\w*)\n(.*?)```", re.DOTALL)
    _INLINE_CODE_RE = re.compile(r"`([^`]+)`")
    _HEADING_RE = re.compile(r"^(#{1,6})\s+(.+)$")
    _LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
    _IMAGE_RE = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")
    _HR_RE = re.compile(r"^(---+|\*\*\*+|___+)\s*$")
    _BLOCKQUOTE_RE = re.compile(r"^>\s?(.*)$")
    _UL_ITEM_RE = re.compile(r"^[-*+]\s+(.*)$")
    _OL_ITEM_RE = re.compile(r"^\d+\.\s+(.*)$")
    _TABLE_RE = re.compile(r"^\|(.+)\|$")
    _TABLE_SEP_RE = re.compile(r"^\|[\s:|-]+\|$")

    def parse(self, content: str) -> Dict[str, Any]:
        """Parse Markdown content and extract structured information.

        Args:
            content: Markdown formatted text.

        Returns:
            Dictionary with extracted Markdown structure.
        """
        content = content.strip()
        if not content:
            return {}

        result: Dict[str, Any] = {}

        # Basic info
        result["title"] = self._extract_title(content)
        result["word_count"] = len(content.split())
        result["line_count"] = content.count("\n") + 1
        result["char_count"] = len(content)

        # Structure
        result["headings"] = self._extract_headings(content)
        result["code_blocks"] = self._extract_code_blocks(content)
        result["links"] = self._extract_links(content)
        result["images"] = self._extract_images(content)
        result["blockquotes"] = self._extract_blockquotes(content)
        result["lists"] = self._extract_lists(content)
        result["tables"] = self._extract_tables(content)
        result["horizontal_rules"] = self._count_horizontal_rules(content)

        # TOC
        result["toc"] = self._generate_toc(result["headings"])

        return result

    def _extract_title(self, content: str) -> str:
        """Extract the document title from the first H1 heading.

        Args:
            content: Markdown content.

        Returns:
            Title string or empty.
        """
        for line in content.split("\n"):
            match = self._HEADING_RE.match(line.strip())
            if match and match.group(1) == "#":
                return match.group(2).strip()
        return ""

    def _extract_headings(self, content: str) -> List[Dict[str, Any]]:
        """Extract all headings with levels and text.

        Args:
            content: Markdown content.

        Returns:
            List of heading dictionaries.
        """
        headings: List[Dict[str, Any]] = []
        for line in content.split("\n"):
            match = self._HEADING_RE.match(line.strip())
            if match:
                level = len(match.group(1))
                text = match.group(2).strip()
                # Remove inline formatting
                text = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
                text = re.sub(r"\*([^*]+)\*", r"\1", text)
                text = re.sub(r"`([^`]+)`", r"\1", text)
                headings.append({
                    "level": level,
                    "text": text,
                    "id": re.sub(r"[^a-zA-Z0-9]+", "-", text.lower()).strip("-"),
                })
        return headings

    def _extract_code_blocks(self, content: str) -> List[Dict[str, str]]:
        """Extract fenced code blocks with language and content.

        Args:
            content: Markdown content.

        Returns:
            List of code block dictionaries.
        """
        blocks: List[Dict[str, str]] = []
        for match in self._FENCED_CODE_RE.finditer(content):
            language = match.group(1) or "text"
            code = match.group(2).strip()
            blocks.append({"language": language, "code": code})
        return blocks

    def _extract_links(self, content: str) -> List[Dict[str, str]]:
        """Extract all markdown links.

        Args:
            content: Markdown content.

        Returns:
            List of link dictionaries.
        """
        links: List[Dict[str, str]] = []
        for match in self._LINK_RE.finditer(content):
            text = match.group(1)
            url = match.group(2)
            links.append({"text": text, "url": url})
        return links

    def _extract_images(self, content: str) -> List[Dict[str, str]]:
        """Extract all markdown images.

        Args:
            content: Markdown content.

        Returns:
            List of image dictionaries.
        """
        images: List[Dict[str, str]] = []
        for match in self._IMAGE_RE.finditer(content):
            alt = match.group(1)
            url = match.group(2)
            images.append({"alt": alt, "url": url})
        return images

    def _extract_blockquotes(self, content: str) -> List[str]:
        """Extract blockquote content.

        Args:
            content: Markdown content.

        Returns:
            List of blockquote text strings.
        """
        quotes: List[str] = []
        for line in content.split("\n"):
            match = self._BLOCKQUOTE_RE.match(line.strip())
            if match:
                quotes.append(match.group(1).strip())
        return quotes

    def _extract_lists(self, content: str) -> List[Dict[str, Any]]:
        """Extract list items (both ordered and unordered).

        Args:
            content: Markdown content.

        Returns:
            List of list dictionaries with type and items.
        """
        lists: List[Dict[str, Any]] = []
        current_list: Optional[Dict[str, Any]] = None

        for line in content.split("\n"):
            stripped = line.strip()

            ul_match = self._UL_ITEM_RE.match(stripped)
            ol_match = self._OL_ITEM_RE.match(stripped)

            if ul_match:
                list_type = "unordered"
                item_text = ul_match.group(1).strip()
            elif ol_match:
                list_type = "ordered"
                item_text = ol_match.group(1).strip()
            else:
                current_list = None
                continue

            if current_list is None or current_list["type"] != list_type:
                current_list = {"type": list_type, "items": []}
                lists.append(current_list)

            current_list["items"].append(item_text)

        return lists

    def _extract_tables(self, content: str) -> List[Dict[str, Any]]:
        """Extract markdown tables.

        Args:
            content: Markdown content.

        Returns:
            List of table dictionaries with headers and rows.
        """
        tables: List[Dict[str, Any]] = []
        lines = content.split("\n")
        i = 0

        while i < len(lines):
            line = lines[i].strip()
            if self._TABLE_RE.match(line):
                # Found table start
                headers = [cell.strip() for cell in line.strip("|").split("|")]
                i += 1

                # Skip separator line
                if i < len(lines) and self._TABLE_SEP_RE.match(lines[i].strip()):
                    i += 1

                rows: List[List[str]] = []
                while i < len(lines):
                    row_line = lines[i].strip()
                    if self._TABLE_RE.match(row_line):
                        cells = [cell.strip() for cell in row_line.strip("|").split("|")]
                        rows.append(cells)
                        i += 1
                    else:
                        break

                tables.append({"headers": headers, "rows": rows})
            else:
                i += 1

        return tables

    def _count_horizontal_rules(self, content: str) -> int:
        """Count horizontal rules in the content.

        Args:
            content: Markdown content.

        Returns:
            Number of horizontal rules.
        """
        count = 0
        for line in content.split("\n"):
            if self._HR_RE.match(line.strip()):
                count += 1
        return count

    def _generate_toc(self, headings: List[Dict[str, Any]]) -> str:
        """Generate a table of contents from headings.

        Args:
            headings: List of heading dictionaries.

        Returns:
            TOC as a formatted string.
        """
        lines: List[str] = []
        for heading in headings:
            indent = "  " * (heading["level"] - 1)
            lines.append(f"{indent}- {heading['text']}")
        return "\n".join(lines)
