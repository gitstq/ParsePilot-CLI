"""Formatting utilities for structured output display.

Provides functions for rendering data as tables, trees, and other
human-readable formats in the terminal.
"""

import json
import math
import os
import time
from typing import Any, Dict, List, Optional, Sequence, Union


def truncate_string(text: str, max_length: int = 80, suffix: str = "...") -> str:
    """Truncate a string to a maximum length with an ellipsis suffix.

    Args:
        text: The input string.
        max_length: Maximum allowed length including suffix.
        suffix: Suffix to append when truncation occurs.

    Returns:
        The truncated string or the original if within limits.
    """
    if len(text) <= max_length:
        return text
    return text[: max_length - len(suffix)] + suffix


def format_size(size_bytes: int) -> str:
    """Format a byte count as a human-readable size string.

    Args:
        size_bytes: Size in bytes.

    Returns:
        Formatted size string (e.g., "1.23 KB", "4.56 MB").
    """
    if size_bytes < 0:
        return "0 B"
    if size_bytes == 0:
        return "0 B"

    units = ["B", "KB", "MB", "GB", "TB", "PB"]
    unit_index = 0
    size = float(size_bytes)

    while size >= 1024.0 and unit_index < len(units) - 1:
        size /= 1024.0
        unit_index += 1

    if size == int(size):
        return f"{int(size)} {units[unit_index]}"
    return f"{size:.2f} {units[unit_index]}"


def format_duration(seconds: float) -> str:
    """Format a duration in seconds as a human-readable string.

    Args:
        seconds: Duration in seconds.

    Returns:
        Formatted duration string (e.g., "1.23s", "2m 3.45s").
    """
    if seconds < 0.001:
        return f"{seconds * 1_000_000:.0f}us"
    if seconds < 1.0:
        return f"{seconds * 1000:.1f}ms"
    if seconds < 60.0:
        return f"{seconds:.2f}s"

    minutes = int(seconds // 60)
    remaining = seconds % 60
    if minutes < 60:
        return f"{minutes}m {remaining:.1f}s"

    hours = int(minutes // 60)
    remaining_minutes = minutes % 60
    return f"{hours}h {remaining_minutes}m"


def format_table(
    headers: List[str],
    rows: List[List[str]],
    padding: int = 2,
    max_col_width: Optional[int] = None,
) -> str:
    """Format data as an aligned plain-text table.

    Args:
        headers: Column header strings.
        rows: List of rows, each row is a list of cell strings.
        padding: Horizontal padding inside each cell.
        max_col_width: Maximum width per column, None for unlimited.

    Returns:
        A formatted table string.
    """
    if not headers or not rows:
        return ""

    all_rows = [headers] + rows
    num_cols = len(headers)

    # Calculate column widths
    col_widths: List[int] = [0] * num_cols
    for row in all_rows:
        for i, cell in enumerate(row):
            if i < num_cols:
                cell_len = len(str(cell))
                if max_col_width and cell_len > max_col_width:
                    cell_len = max_col_width
                col_widths[i] = max(col_widths[i], cell_len)

    # Build separator line
    sep_parts = []
    for w in col_widths:
        sep_parts.append("-" * (w + padding * 2))
    separator = "+" + "+".join(sep_parts) + "+"

    # Build header line
    header_parts = []
    for i, h in enumerate(headers):
        cell = str(h).ljust(col_widths[i])
        header_parts.append(" " * padding + cell + " " * padding)
    header_line = "|" + "|".join(header_parts) + "|"

    # Build data rows
    data_lines: List[str] = []
    for row in rows:
        row_parts = []
        for i in range(num_cols):
            cell_val = str(row[i]) if i < len(row) else ""
            if max_col_width and len(cell_val) > max_col_width:
                cell_val = cell_val[: max_col_width - 3] + "..."
            cell = cell_val.ljust(col_widths[i])
            row_parts.append(" " * padding + cell + " " * padding)
        data_lines.append("|" + "|".join(row_parts) + "|")

    lines = [separator, header_line, separator] + data_lines + [separator]
    return "\n".join(lines)


def format_tree(
    data: Union[Dict[str, Any], List[Any]],
    prefix: str = "",
    is_last: bool = True,
    max_depth: int = 10,
    current_depth: int = 0,
) -> str:
    """Format data as a tree structure for terminal display.

    Args:
        data: The data structure to render (dict or list).
        prefix: Current line prefix for recursion.
        is_last: Whether the current node is the last sibling.
        max_depth: Maximum recursion depth.
        current_depth: Current recursion depth.

    Returns:
        A tree-formatted string.
    """
    if current_depth >= max_depth:
        return f"{prefix}{'    ' if is_last else '|   '}... (max depth)\n"

    lines: List[str] = []
    connector = "`-- " if is_last else "|-- "

    if isinstance(data, dict):
        items = list(data.items())
        for idx, (key, value) in enumerate(items):
            is_last_item = idx == len(items) - 1
            new_prefix = prefix + ("    " if is_last else "|   ")

            if isinstance(value, (dict, list)):
                if isinstance(value, dict) and len(value) == 0:
                    lines.append(f"{prefix}{connector}{key}: {{}}")
                elif isinstance(value, list) and len(value) == 0:
                    lines.append(f"{prefix}{connector}{key}: []")
                else:
                    lines.append(f"{prefix}{connector}{key}:")
                    lines.append(format_tree(value, new_prefix, is_last_item, max_depth, current_depth + 1))
            else:
                val_str = truncate_string(str(value), 60)
                lines.append(f"{prefix}{connector}{key}: {val_str}")

    elif isinstance(data, list):
        for idx, item in enumerate(data):
            is_last_item = idx == len(data) - 1
            new_prefix = prefix + ("    " if is_last else "|   ")

            if isinstance(item, (dict, list)):
                lines.append(f"{prefix}{connector}[{idx}]:")
                lines.append(format_tree(item, new_prefix, is_last_item, max_depth, current_depth + 1))
            else:
                val_str = truncate_string(str(item), 60)
                lines.append(f"{prefix}{connector}[{idx}]: {val_str}")

    return "\n".join(lines)


def format_yaml_like(data: Any, indent: int = 0) -> str:
    """Format data in a YAML-like style for display.

    Args:
        data: The data to format.
        indent: Current indentation level.

    Returns:
        YAML-like formatted string.
    """
    prefix = "  " * indent
    lines: List[str] = []

    if isinstance(data, dict):
        for key, value in data.items():
            if isinstance(value, (dict, list)):
                lines.append(f"{prefix}{key}:")
                lines.append(format_yaml_like(value, indent + 1))
            else:
                val_str = str(value)
                if isinstance(value, str) and (" " in value or ":" in value):
                    val_str = f'"{value}"'
                lines.append(f"{prefix}{key}: {val_str}")
    elif isinstance(data, list):
        for item in data:
            if isinstance(item, (dict, list)):
                lines.append(f"{prefix}-")
                lines.append(format_yaml_like(item, indent + 1))
            else:
                val_str = str(item)
                if isinstance(item, str) and (" " in val_str or ":" in val_str):
                    val_str = f'"{item}"'
                lines.append(f"{prefix}- {val_str}")
    else:
        lines.append(f"{prefix}{data}")

    return "\n".join(lines)
