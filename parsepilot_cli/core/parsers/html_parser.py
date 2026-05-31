"""HTML format parser.

Parses HTML content and extracts structure, metadata, and text content
using a lightweight pure-Python approach.
"""

import re
from typing import Any, Dict, List, Optional

from parsepilot_cli.core.parser import BaseParser, register_parser


@register_parser("html", [".html", ".htm", ".xhtml"])
class HtmlParser(BaseParser):
    """Parser for HTML files.

    Extracts document structure including:
        - Title and meta information
        - Headings hierarchy
        - Links and images
        - Scripts and stylesheets
        - Text content summary
    """

    # Tag patterns
    _DOCTYPE_RE = re.compile(r"<!DOCTYPE\s+[^>]+>", re.IGNORECASE)
    _TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.IGNORECASE | re.DOTALL)
    _META_RE = re.compile(r"<meta\s+([^>]+)>", re.IGNORECASE)
    _HEADING_RE = re.compile(r"<(h[1-6])[^>]*>(.*?)</\1>", re.IGNORECASE | re.DOTALL)
    _LINK_RE = re.compile(r"<a\s+[^>]*href\s*=\s*['\"]([^'\"]+)['\"][^>]*>(.*?)</a>", re.IGNORECASE | re.DOTALL)
    _IMG_RE = re.compile(r"<img\s+[^>]*src\s*=\s*['\"]([^'\"]+)['\"][^>]*>", re.IGNORECASE)
    _SCRIPT_RE = re.compile(r"<script[^>]*src\s*=\s*['\"]([^'\"]+)['\"][^>]*>", re.IGNORECASE)
    _STYLE_RE = re.compile(r"<link\s+[^>]*rel\s*=\s*['\"]stylesheet['\"][^>]*href\s*=\s*['\"]([^'\"]+)['\"][^>]*>", re.IGNORECASE)
    _TAG_RE = re.compile(r"<(\w+)(?:\s[^>]*)?>")
    _CLOSE_TAG_RE = re.compile(r"</(\w+)\s*>")
    _SELF_CLOSE_RE = re.compile(r"<(\w+)\s+[^>]*/>")
    _COMMENT_RE = re.compile(r"<!--(.*?)-->", re.DOTALL)

    def parse(self, content: str) -> Dict[str, Any]:
        """Parse HTML content and extract structured information.

        Args:
            content: HTML formatted text.

        Returns:
            Dictionary with extracted HTML structure and metadata.
        """
        content = content.strip()
        if not content:
            return {}

        result: Dict[str, Any] = {}

        # Document info
        result["doctype"] = self._extract_doctype(content)
        result["title"] = self._extract_title(content)
        result["meta"] = self._extract_meta(content)

        # Structure
        result["headings"] = self._extract_headings(content)
        result["links"] = self._extract_links(content)
        result["images"] = self._extract_images(content)
        result["scripts"] = self._extract_scripts(content)
        result["stylesheets"] = self._extract_stylesheets(content)

        # Tag statistics
        result["tag_stats"] = self._count_tags(content)

        # Text content
        result["text_content"] = self._extract_text(content)
        result["text_length"] = len(result["text_content"])

        # Comments
        result["comments"] = self._extract_comments(content)

        return result

    def _extract_doctype(self, content: str) -> str:
        """Extract DOCTYPE declaration.

        Args:
            content: HTML content.

        Returns:
            DOCTYPE string or empty.
        """
        match = self._DOCTYPE_RE.search(content)
        return match.group(0) if match else ""

    def _extract_title(self, content: str) -> str:
        """Extract page title.

        Args:
            content: HTML content.

        Returns:
            Title text or empty string.
        """
        match = self._TITLE_RE.search(content)
        if match:
            return self._strip_tags(match.group(1)).strip()
        return ""

    def _extract_meta(self, content: str) -> List[Dict[str, str]]:
        """Extract meta tags.

        Args:
            content: HTML content.

        Returns:
            List of meta tag dictionaries.
        """
        metas: List[Dict[str, str]] = []
        for match in self._META_RE.finditer(content):
            attrs_str = match.group(1)
            attrs = self._parse_attributes(attrs_str)
            metas.append(attrs)
        return metas

    def _extract_headings(self, content: str) -> List[Dict[str, str]]:
        """Extract headings with their levels and text.

        Args:
            content: HTML content.

        Returns:
            List of heading dictionaries.
        """
        headings: List[Dict[str, str]] = []
        for match in self._HEADING_RE.finditer(content):
            level = match.group(1)
            text = self._strip_tags(match.group(2)).strip()
            headings.append({"level": level, "text": text})
        return headings

    def _extract_links(self, content: str) -> List[Dict[str, str]]:
        """Extract hyperlinks.

        Args:
            content: HTML content.

        Returns:
            List of link dictionaries with href and text.
        """
        links: List[Dict[str, str]] = []
        for match in self._LINK_RE.finditer(content):
            href = match.group(1)
            text = self._strip_tags(match.group(2)).strip()
            links.append({"href": href, "text": text})
        return links

    def _extract_images(self, content: str) -> List[Dict[str, str]]:
        """Extract image sources.

        Args:
            content: HTML content.

        Returns:
            List of image src URLs.
        """
        images: List[Dict[str, str]] = []
        for match in self._IMG_RE.finditer(content):
            src = match.group(1)
            images.append({"src": src})
        return images

    def _extract_scripts(self, content: str) -> List[str]:
        """Extract external script sources.

        Args:
            content: HTML content.

        Returns:
            List of script src URLs.
        """
        return [m.group(1) for m in self._SCRIPT_RE.finditer(content)]

    def _extract_stylesheets(self, content: str) -> List[str]:
        """Extract external stylesheet links.

        Args:
            content: HTML content.

        Returns:
            List of stylesheet href URLs.
        """
        return [m.group(1) for m in self._STYLE_RE.finditer(content)]

    def _count_tags(self, content: str) -> Dict[str, int]:
        """Count occurrences of each HTML tag.

        Args:
            content: HTML content.

        Returns:
            Dictionary of tag names to counts.
        """
        counts: Dict[str, int] = {}
        for match in self._TAG_RE.finditer(content):
            tag = match.group(1).lower()
            counts[tag] = counts.get(tag, 0) + 1
        return dict(sorted(counts.items(), key=lambda x: -x[1]))

    def _extract_text(self, content: str) -> str:
        """Extract plain text content from HTML.

        Args:
            content: HTML content.

        Returns:
            Plain text with tags removed.
        """
        # Remove script and style blocks
        text = re.sub(r"<script[^>]*>.*?</script>", "", content, flags=re.IGNORECASE | re.DOTALL)
        text = re.sub(r"<style[^>]*>.*?</style>", "", text, flags=re.IGNORECASE | re.DOTALL)
        # Remove all tags
        text = self._strip_tags(text)
        # Normalize whitespace
        text = re.sub(r"\s+", " ", text).strip()
        return text

    def _extract_comments(self, content: str) -> List[str]:
        """Extract HTML comments.

        Args:
            content: HTML content.

        Returns:
            List of comment strings.
        """
        return [m.group(1).strip() for m in self._COMMENT_RE.finditer(content)]

    def _strip_tags(self, text: str) -> str:
        """Remove all HTML tags from text.

        Args:
            text: Text with HTML tags.

        Returns:
            Plain text without tags.
        """
        return re.sub(r"<[^>]+>", "", text)

    def _parse_attributes(self, attrs_str: str) -> Dict[str, str]:
        """Parse HTML attribute string into a dictionary.

        Args:
            attrs_str: Attribute string from a tag.

        Returns:
            Dictionary of attribute names to values.
        """
        attrs: Dict[str, str] = {}
        for match in re.finditer(r'(\w+)[\s]*=[\s]*["\']([^"\']*)["\']', attrs_str):
            attrs[match.group(1).lower()] = match.group(2)
        return attrs
