"""TUI Dashboard for ParsePilot-CLI.

Provides an interactive terminal dashboard for browsing and inspecting
parsed file results. Uses a simple text-based UI approach that works
across platforms without requiring curses (which has limited Windows support).
"""

import os
import sys
import time
from typing import Any, Dict, List, Optional

from parsepilot_cli.utils.colors import Colors, Style


class Dashboard:
    """Interactive text-based dashboard for displaying parse results.

    Provides a simple terminal UI with:
        - File list view
        - Detail view for individual files
        - Search/filter functionality
        - Navigation controls
        - Summary statistics

    Usage:
        dashboard = Dashboard(results)
        dashboard.run()
    """

    def __init__(self, results: Optional[List[Dict[str, Any]]] = None) -> None:
        """Initialize the dashboard with parse results.

        Args:
            results: List of parse result dictionaries.
        """
        self._results: List[Dict[str, Any]] = results or []
        self._current_index: int = 0
        self._running: bool = False
        self._view: str = "list"  # "list" or "detail"
        self._filter_text: str = ""
        self._scroll_offset: int = 0

    def set_results(self, results: List[Dict[str, Any]]) -> None:
        """Set or update the dashboard results.

        Args:
            results: List of parse result dictionaries.
        """
        self._results = results
        self._current_index = 0
        self._scroll_offset = 0

    def run(self) -> None:
        """Start the interactive dashboard.

        Provides a simple loop-based interface with keyboard commands.
        """
        self._running = True

        # Clear screen
        self._clear_screen()

        while self._running:
            self._render()
            self._handle_input()

        # Clear screen on exit
        self._clear_screen()
        print(f"{Colors.CYAN}ParsePilot Dashboard closed.{Colors.RESET}")

    def render_static(self) -> str:
        """Render the dashboard as a static string (non-interactive mode).

        Returns:
            Complete dashboard output as a string.
        """
        lines: List[str] = []
        lines.append(self._render_header())
        lines.append("")
        lines.append(self._render_summary())
        lines.append("")
        lines.append(self._render_file_list())
        lines.append("")
        lines.append(self._render_footer())
        return "\n".join(lines)

    def _clear_screen(self) -> None:
        """Clear the terminal screen."""
        # ANSI escape to clear screen and move cursor to top
        sys.stdout.write("\033[2J\033[H")
        sys.stdout.flush()

    def _render(self) -> None:
        """Render the current dashboard view."""
        self._clear_screen()

        lines: List[str] = []
        lines.append(self._render_header())
        lines.append("")

        if self._view == "list":
            lines.append(self._render_summary())
            lines.append("")
            lines.append(self._render_file_list())
        else:
            lines.append(self._render_detail())

        lines.append("")
        lines.append(self._render_footer())

        output = "\n".join(lines)
        print(output, end="")

    def _render_header(self) -> str:
        """Render the dashboard header.

        Returns:
            Header string.
        """
        width = self._terminal_width()
        separator = "-" * min(width, 60)

        return (
            f"{Colors.BOLD}{Colors.CYAN}ParsePilot Dashboard{Colors.RESET} "
            f"{Colors.DIM}v1.0.0{Colors.RESET}\n"
            f"{separator}"
        )

    def _render_summary(self) -> str:
        """Render summary statistics.

        Returns:
            Summary section string.
        """
        total = len(self._results)
        if total == 0:
            return f"{Colors.YELLOW}No files loaded.{Colors.RESET}"

        formats: Dict[str, int] = {}
        errors = 0
        total_size = 0

        for r in self._results:
            fmt = r.get("format", "unknown")
            formats[fmt] = formats.get(fmt, 0) + 1
            if not r.get("success", True):
                errors += 1
            total_size += r.get("metadata", {}).get("file_size", 0)

        lines: List[str] = []
        lines.append(f"{Colors.BOLD}Summary:{Colors.RESET}")
        lines.append(f"  Files: {Colors.GREEN}{total}{Colors.RESET} | "
                     f"Formats: {len(formats)} | "
                     f"Errors: {Colors.RED if errors else ''}{errors}{Colors.RESET if errors else ''} | "
                     f"Total Size: {self._format_size(total_size)}")

        if formats:
            fmt_str = ", ".join(f"{k}:{v}" for k, v in sorted(formats.items()))
            lines.append(f"  Formats: {Colors.DIM}{fmt_str}{Colors.RESET}")

        return "\n".join(lines)

    def _render_file_list(self) -> str:
        """Render the file list view.

        Returns:
            File list section string.
        """
        if not self._results:
            return f"{Colors.YELLOW}No files to display.{Colors.RESET}"

        lines: List[str] = []
        lines.append(f"{Colors.BOLD}Files:{Colors.RESET}")

        # Apply filter
        filtered = self._results
        if self._filter_text:
            filtered = [
                r for r in self._results
                if self._filter_text.lower() in r.get("filepath", "").lower()
            ]

        if not filtered:
            lines.append(f"  {Colors.YELLOW}No files match filter: '{self._filter_text}'{Colors.RESET}")
            return "\n".join(lines)

        # Paginate
        page_size = self._terminal_height() - 15
        start = self._scroll_offset
        end = min(start + page_size, len(filtered))

        for i in range(start, end):
            r = filtered[i]
            filepath = r.get("filepath", "unknown")
            fmt = r.get("format", "unknown")
            success = r.get("success", True)
            size = r.get("metadata", {}).get("file_size", 0)

            # Truncate filepath
            display_path = filepath
            if len(display_path) > 50:
                display_path = "..." + display_path[-47:]

            # Status indicator
            if i == self._current_index and self._view == "list":
                marker = f"{Colors.BOLD}{Colors.BLUE}>{Colors.RESET} "
            else:
                marker = "  "

            # Success/error indicator
            status = f"{Colors.GREEN}OK{Colors.RESET}" if success else f"{Colors.RED}ERR{Colors.RESET}"

            lines.append(
                f"{marker}{status} {Colors.DIM}[{fmt:>8}]{Colors.RESET} "
                f"{self._format_size(size):>8}  {display_path}"
            )

        # Page info
        if len(filtered) > page_size:
            lines.append(f"\n  {Colors.DIM}Showing {start + 1}-{end} of {len(filtered)} "
                         f"(scroll: j/k, page: J/K){Colors.RESET}")

        return "\n".join(lines)

    def _render_detail(self) -> str:
        """Render the detail view for the current file.

        Returns:
            Detail view string.
        """
        if not self._results or self._current_index >= len(self._results):
            return f"{Colors.YELLOW}No file selected.{Colors.RESET}"

        r = self._results[self._current_index]
        lines: List[str] = []

        filepath = r.get("filepath", "unknown")
        fmt = r.get("format", "unknown")
        encoding = r.get("encoding", "unknown")
        parse_time = r.get("parse_time", 0)
        success = r.get("success", True)
        errors = r.get("errors", [])
        metadata = r.get("metadata", {})
        data = r.get("data", None)

        lines.append(f"{Colors.BOLD}File Detail:{Colors.RESET}")
        lines.append(f"  Path:     {filepath}")
        lines.append(f"  Format:   {fmt}")
        lines.append(f"  Encoding: {encoding}")
        lines.append(f"  Time:     {parse_time:.4f}s")
        lines.append(f"  Status:   {Colors.GREEN}OK{Colors.RESET}" if success
                     else f"  Status:   {Colors.RED}FAILED{Colors.RESET}")

        if metadata:
            lines.append(f"\n{Colors.BOLD}Metadata:{Colors.RESET}")
            for key, value in metadata.items():
                lines.append(f"  {key}: {value}")

        if errors:
            lines.append(f"\n{Colors.RED}{Colors.BOLD}Errors:{Colors.RESET}")
            for err in errors:
                lines.append(f"  {Colors.RED}- {err}{Colors.RESET}")

        if data is not None:
            lines.append(f"\n{Colors.BOLD}{Colors.YELLOW}Data:{Colors.RESET}")
            data_str = self._format_data(data, max_lines=30)
            lines.append(data_str)

        return "\n".join(lines)

    def _render_footer(self) -> str:
        """Render the footer with navigation hints.

        Returns:
            Footer string.
        """
        if self._view == "list":
            controls = (
                f"{Colors.DIM}"
                f"[j/k] Navigate | [Enter] Detail | [f] Filter | "
                f"[q] Quit | [r] Refresh"
                f"{Colors.RESET}"
            )
        else:
            controls = (
                f"{Colors.DIM}"
                f"[Backspace] Back | [j/k] Prev/Next | [q] Quit"
                f"{Colors.RESET}"
            )

        return controls

    def _handle_input(self) -> None:
        """Handle keyboard input for navigation.

        Uses non-blocking input where available, falls back to
        simple input() for maximum compatibility.
        """
        try:
            # Try to read a single character (Unix)
            if hasattr(sys.stdin, "fileno") and os.isatty(sys.stdin.fileno()):
                import select
                if select.select([sys.stdin], [], [], 0.1)[0]:
                    key = sys.stdin.read(1)
                else:
                    return
            else:
                # Non-interactive fallback
                return
        except (ImportError, OSError):
            return

        key_lower = key.lower()

        if key_lower == "q":
            self._running = False
        elif self._view == "list":
            self._handle_list_input(key, key_lower)
        else:
            self._handle_detail_input(key, key_lower)

    def _handle_list_input(self, key: str, key_lower: str) -> None:
        """Handle input in list view.

        Args:
            key: Raw key character.
            key_lower: Lowercase key character.
        """
        if key_lower == "j" or key == "\x1b[B":  # Down arrow
            if self._current_index < len(self._results) - 1:
                self._current_index += 1
                if self._current_index >= self._scroll_offset + self._terminal_height() - 15:
                    self._scroll_offset += 1
        elif key_lower == "k" or key == "\x1b[A":  # Up arrow
            if self._current_index > 0:
                self._current_index -= 1
                if self._current_index < self._scroll_offset:
                    self._scroll_offset = max(0, self._scroll_offset - 1)
        elif key == "\r" or key == "\n":  # Enter
            self._view = "detail"
        elif key_lower == "f":
            print(f"\n  Filter: ", end="", flush=True)
            try:
                self._filter_text = input().strip()
            except EOFError:
                self._filter_text = ""
            self._scroll_offset = 0
        elif key_lower == "r":
            self._filter_text = ""
            self._scroll_offset = 0

    def _handle_detail_input(self, key: str, key_lower: str) -> None:
        """Handle input in detail view.

        Args:
            key: Raw key character.
            key_lower: Lowercase key character.
        """
        if key == "\x7f" or key == "\x08" or key_lower == "b":
            self._view = "list"
        elif key_lower == "j":
            if self._current_index < len(self._results) - 1:
                self._current_index += 1
        elif key_lower == "k":
            if self._current_index > 0:
                self._current_index -= 1

    def _format_data(self, data: Any, max_lines: int = 30) -> str:
        """Format parsed data for display.

        Args:
            data: The data to format.
            max_lines: Maximum number of lines to show.

        Returns:
            Formatted data string.
        """
        import json

        try:
            formatted = json.dumps(data, indent=2, ensure_ascii=False, default=str)
        except (TypeError, ValueError):
            formatted = str(data)

        lines = formatted.split("\n")
        if len(lines) > max_lines:
            lines = lines[:max_lines]
            lines.append(f"{Colors.DIM}... ({len(formatted.split(chr(10)))} total lines){Colors.RESET}")

        return "\n".join(lines)

    def _format_size(self, size_bytes: int) -> str:
        """Format byte size to human-readable string.

        Args:
            size_bytes: Size in bytes.

        Returns:
            Formatted size string.
        """
        if size_bytes < 1024:
            return f"{size_bytes}B"
        if size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.1f}KB"
        return f"{size_bytes / (1024 * 1024):.1f}MB"

    def _terminal_width(self) -> int:
        """Get terminal width.

        Returns:
            Terminal width in characters, default 80.
        """
        try:
            size = os.get_terminal_size()
            return size.columns
        except OSError:
            return 80

    def _terminal_height(self) -> int:
        """Get terminal height.

        Returns:
            Terminal height in lines, default 24.
        """
        try:
            size = os.get_terminal_size()
            return size.lines
        except OSError:
            return 24
