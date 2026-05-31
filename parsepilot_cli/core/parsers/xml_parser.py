"""XML format parser.

Pure Python XML parser using the standard library xml.etree.ElementTree.
"""

import re
import xml.etree.ElementTree as ET
from typing import Any, Dict, List, Optional
from xml.etree.ElementTree import Element

from parsepilot_cli.core.parser import BaseParser, register_parser


@register_parser("xml", [".xml", ".xsl", ".xslt", ".xsd", ".svg", ".plist"])
class XmlParser(BaseParser):
    """Parser for XML files using ElementTree.

    Converts XML elements to Python dictionaries with support for
    attributes, nested elements, and text content.
    """

    def parse(self, content: str) -> Dict[str, Any]:
        """Parse XML content into a Python dictionary.

        Args:
            content: XML formatted text.

        Returns:
            Dictionary with tag, attributes, children, and text content.

        Raises:
            ValueError: If XML content is invalid.
        """
        content = content.strip()
        if not content:
            return {}

        try:
            root = ET.fromstring(content)
            return self._element_to_dict(root)
        except ET.ParseError as exc:
            raise ValueError(f"Invalid XML: {exc}") from exc

    def _element_to_dict(self, element: Element) -> Dict[str, Any]:
        """Convert an XML Element to a dictionary.

        Args:
            element: An ElementTree Element.

        Returns:
            Dictionary representation of the element.
        """
        result: Dict[str, Any] = {
            "tag": element.tag,
        }

        # Attributes
        if element.attrib:
            result["attributes"] = dict(element.attrib)

        # Text content
        text = (element.text or "").strip()
        if text:
            result["text"] = text

        # Tail text (text after closing tag, before next sibling)
        tail = (element.tail or "").strip()
        if tail:
            result["tail"] = tail

        # Children
        children = list(element)
        if children:
            if len(children) == 1:
                result["children"] = [self._element_to_dict(children[0])]
            else:
                result["children"] = [self._element_to_dict(child) for child in children]

        return result
