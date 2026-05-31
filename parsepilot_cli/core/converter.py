"""Output format converter for ParseResult objects.

Converts parsed results to various output formats including JSON, YAML-like,
table, tree, and plain text representations.
"""

import json
from typing import Any, Dict, List, Optional

from parsepilot_cli.core.parser import ParseResult
from parsepilot_cli.utils.colors import Colors
from parsepilot_cli.utils.formatting import format_table, format_tree, format_yaml_like


class OutputConverter:
    """Converts ParseResult objects to various output formats.

    Supported output formats:
        - json: JSON formatted output
        - yaml: YAML-like formatted output
        - table: Aligned table format
        - tree: Tree structure visualization
        - text: Plain text output

    Usage:
        converter = OutputConverter()
        output = converter.convert(result, format="json")
    """

    def __init__(self, color: bool = True) -> None:
        """Initialize the output converter.

        Args:
            color: Whether to use ANSI color codes in output.
        """
        self._color = color and Colors.enabled()

    def convert(
        self,
        result: ParseResult,
        output_format: str = "text",
        compact: bool = False,
    ) -> str:
        """Convert a ParseResult to the specified output format.

        Args:
            result: The parse result to convert.
            output_format: Target format (json, yaml, table, tree, text).
            compact: Use compact representation where possible.

        Returns:
            Formatted string output.
        """
        converters = {
            "json": self._to_json,
            "yaml": self._to_yaml,
            "yml": self._to_yaml,
            "table": self._to_table,
            "tree": self._to_tree,
            "text": self._to_text,
            "txt": self._to_text,
        }

        converter = converters.get(output_format.lower(), self._to_text)
        return converter(result, compact)

    def _to_json(self, result: ParseResult, compact: bool = False) -> str:
        """Convert result to JSON format.

        Args:
            result: The parse result.
            compact: If True, use compact JSON without indentation.

        Returns:
            JSON formatted string.
        """
        indent = None if compact else 2
        return json.dumps(result.to_dict(), indent=indent, ensure_ascii=False)

    def _to_yaml(self, result: ParseResult, compact: bool = False) -> str:
        """Convert result to YAML-like format.

        Args:
            result: The parse result.
            compact: If True, omit metadata.

        Returns:
            YAML-like formatted string.
        """
        lines: List[str] = []

        # Header
        header = f"# ParsePilot Result - {result.format_name}"
        if result.filepath:
            header += f" ({result.filepath})"
        lines.append(header)
        lines.append("")

        if not compact:
            lines.append("metadata:")
            lines.append(f"  encoding: {result.encoding}")
            lines.append(f"  parse_time: {result.parse_time:.4f}s")
            lines.append(f"  success: {result.success}")
            if result.errors:
                lines.append("  errors:")
                for err in result.errors:
                    lines.append(f"    - {err}")
            for key, value in result.metadata.items():
                lines.append(f"  {key}: {value}")
            lines.append("")

        lines.append("data:")
        if result.data is not None:
            data_str = format_yaml_like(result.data, indent=1)
            lines.append(data_str)
        else:
            lines.append("  null")

        return "\n".join(lines)

    def _to_table(self, result: ParseResult, compact: bool = False) -> str:
        """Convert result to table format.

        Args:
            result: The parse result.
            compact: If True, show minimal columns.

        Returns:
            Table formatted string.
        """
        lines: List[str] = []

        # Summary table
        if not compact:
            headers = ["Property", "Value"]
            rows: List[List[str]] = [
                ["Format", result.format_name],
                ["Encoding", result.encoding],
                ["Success", str(result.success)],
                ["Parse Time", f"{result.parse_time:.4f}s"],
            ]
            if result.filepath:
                rows.insert(0, ["File", result.filepath])
            for key, value in result.metadata.items():
                rows.append([key, str(value)])
            lines.append(format_table(headers, rows))
            lines.append("")

        # Data table
        if isinstance(result.data, dict):
            headers = ["Key", "Value"]
            rows = [[str(k), str(v)] for k, v in result.data.items()]
            lines.append(format_table(headers, rows))
        elif isinstance(result.data, list):
            if result.data and isinstance(result.data[0], dict):
                # List of dicts - use dict keys as columns
                all_keys: List[str] = []
                for item in result.data:
                    if isinstance(item, dict):
                        for k in item:
                            if k not in all_keys:
                                all_keys.append(k)
                headers = all_keys
                rows = []
                for item in result.data:
                    if isinstance(item, dict):
                        rows.append([str(item.get(k, "")) for k in all_keys])
                    else:
                        rows.append([str(item)])
                lines.append(format_table(headers, rows))
            else:
                headers = ["Index", "Value"]
                rows = [[str(i), str(v)] for i, v in enumerate(result.data)]
                lines.append(format_table(headers, rows))
        elif isinstance(result.data, str):
            lines.append(result.data)
        else:
            lines.append(str(result.data) if result.data is not None else "null")

        return "\n".join(lines)

    def _to_tree(self, result: ParseResult, compact: bool = False) -> str:
        """Convert result to tree format.

        Args:
            result: The parse result.
            compact: If True, omit metadata.

        Returns:
            Tree formatted string.
        """
        lines: List[str] = []

        # Header
        if self._color:
            header = f"{Colors.BOLD}{Colors.CYAN}ParsePilot Result{Colors.RESET}"
        else:
            header = "ParsePilot Result"
        lines.append(header)

        if not compact:
            if self._color:
                lines.append(f"{Colors.DIM}Format: {result.format_name} | "
                             f"Encoding: {result.encoding} | "
                             f"Time: {result.parse_time:.4f}s{Colors.RESET}")
            else:
                lines.append(f"Format: {result.format_name} | "
                             f"Encoding: {result.encoding} | "
                             f"Time: {result.parse_time:.4f}s")

        if result.errors:
            for err in result.errors:
                if self._color:
                    lines.append(f"{Colors.RED}Error: {err}{Colors.RESET}")
                else:
                    lines.append(f"Error: {err}")

        lines.append("")

        # Tree data
        if result.data is not None:
            tree_str = format_tree(result.data, max_depth=20)
            lines.append(tree_str)
        else:
            lines.append("(no data)")

        return "\n".join(lines)

    def _to_text(self, result: ParseResult, compact: bool = False) -> str:
        """Convert result to plain text format.

        Args:
            result: The parse result.
            compact: If True, show minimal output.

        Returns:
            Plain text formatted string.
        """
        lines: List[str] = []

        # Header
        if self._color:
            lines.append(f"{Colors.BOLD}{Colors.CYAN}ParsePilot{Colors.RESET} "
                         f"{Colors.DIM}v1.0.0{Colors.RESET}")
        else:
            lines.append("ParsePilot v1.0.0")

        if result.filepath:
            if self._color:
                lines.append(f"{Colors.BOLD}File:{Colors.RESET} {result.filepath}")
            else:
                lines.append(f"File: {result.filepath}")

        if not compact:
            if self._color:
                lines.append(f"{Colors.BOLD}Format:{Colors.RESET} {result.format_name}")
                lines.append(f"{Colors.BOLD}Encoding:{Colors.RESET} {result.encoding}")
                lines.append(f"{Colors.BOLD}Parse Time:{Colors.RESET} {result.parse_time:.4f}s")
                status = f"{Colors.GREEN}OK{Colors.RESET}" if result.success else f"{Colors.RED}FAILED{Colors.RESET}"
                lines.append(f"{Colors.BOLD}Status:{Colors.RESET} {status}")
            else:
                lines.append(f"Format: {result.format_name}")
                lines.append(f"Encoding: {result.encoding}")
                lines.append(f"Parse Time: {result.parse_time:.4f}s")
                status = "OK" if result.success else "FAILED"
                lines.append(f"Status: {status}")

            if result.metadata:
                if self._color:
                    lines.append(f"{Colors.BOLD}Metadata:{Colors.RESET}")
                else:
                    lines.append("Metadata:")
                for key, value in result.metadata.items():
                    lines.append(f"  {key}: {value}")

        if result.errors:
            if self._color:
                lines.append(f"{Colors.RED}{Colors.BOLD}Errors:{Colors.RESET}")
            else:
                lines.append("Errors:")
            for err in result.errors:
                lines.append(f"  - {err}")

        lines.append("")

        # Data section
        if self._color:
            lines.append(f"{Colors.BOLD}{Colors.YELLOW}Data:{Colors.RESET}")
        else:
            lines.append("Data:")

        if result.data is not None:
            if isinstance(result.data, (dict, list)):
                data_str = format_yaml_like(result.data, indent=1)
                lines.append(data_str)
            else:
                lines.append(str(result.data))
        else:
            lines.append("  (empty)")

        return "\n".join(lines)
