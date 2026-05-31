"""Log file parser.

Parses log files and extracts structured entries with timestamps,
log levels, messages, and optional context information.
"""

import re
from collections import Counter
from typing import Any, Dict, List, Optional, Tuple

from parsepilot_cli.core.parser import BaseParser, register_parser


@register_parser("log", [".log"])
class LogParser(BaseParser):
    """Parser for log files.

    Supports common log formats:
        - Syslog format
        - Apache/Nginx access logs
        - Generic timestamped logs
        - Application logs with level indicators
        - Python logging format
        - Java-style logs
        - Custom pattern matching
    """

    # Common log level patterns
    LOG_LEVELS = ["TRACE", "DEBUG", "INFO", "WARN", "WARNING", "ERROR", "FATAL", "CRITICAL"]

    # Common timestamp patterns
    TIMESTAMP_PATTERNS: List[Tuple[str, re.Pattern]] = [
        ("iso8601", re.compile(
            r"(\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:?\d{2})?)"
        )),
        ("syslog", re.compile(
            r"(\w{3}\s+\d{1,2}\s+\d{2}:\d{2}:\d{2})"
        )),
        ("apache", re.compile(
            r"(\d{2}/\w{3}/\d{4}:\d{2}:\d{2}:\d{2}\s+[+-]\d{4})"
        )),
        ("short_time", re.compile(
            r"(\d{2}:\d{2}:\d{2}(?:\.\d+)?)"
        )),
        ("date_time", re.compile(
            r"(\d{4}/\d{2}/\d{2}\s+\d{2}:\d{2}:\d{2})"
        )),
    ]

    # Log entry patterns
    ENTRY_PATTERNS: List[re.Pattern] = [
        # Python logging: 2024-01-01 12:00:00 [LEVEL] message
        re.compile(
            r"^(\d{4}-\d{2}-\d{2}[\sT]\d{2}:\d{2}:\d{2}(?:\.\d+)?)\s*"
            r"(?:\[|(\w+)\s*\]|\s+-\s+)"
            r"(\w+)\s*[-:]?\s*(.*)$"
        ),
        # Standard: [TIMESTAMP] LEVEL message
        re.compile(
            r"^\[?(\d{4}-\d{2}-\d{2}[\sT]\d{2}:\d{2}:\d{2}(?:\.\d+)?)\]?\s*"
            r"\[?(\w+)\]?\s*(.*)$"
        ),
        # Syslog-like: Mon DD HH:MM:SS host process[pid]: message
        re.compile(
            r"^(\w{3}\s+\d{1,2}\s+\d{2}:\d{2}:\d{2})\s+"
            r"(\S+)\s+"
            r"(\S+?)(?:\[(\d+)\])?:\s*(.*)$"
        ),
        # Simple: LEVEL: message
        re.compile(
            r"^(TRACE|DEBUG|INFO|WARN|WARNING|ERROR|FATAL|CRITICAL)\s*[:\]]\s*(.*)$",
            re.IGNORECASE,
        ),
    ]

    def parse(self, content: str) -> Dict[str, Any]:
        """Parse log content and extract structured entries.

        Args:
            content: Log file content.

        Returns:
            Dictionary with parsed log entries and statistics.
        """
        content = content.strip()
        if not content:
            return {"entries": [], "statistics": {}, "levels": {}}

        lines = content.split("\n")
        entries: List[Dict[str, Any]] = []
        level_counter: Counter = Counter()

        for line_num, line in enumerate(lines, start=1):
            entry = self._parse_line(line, line_num)
            if entry:
                entries.append(entry)
                if entry.get("level"):
                    level_counter[entry["level"].upper()] += 1

        # Detect log format
        log_format = self._detect_format(lines)

        return {
            "entries": entries,
            "total_lines": len(lines),
            "parsed_entries": len(entries),
            "statistics": {
                "total_lines": len(lines),
                "parsed_entries": len(entries),
                "parse_rate": len(entries) / max(len(lines), 1) * 100,
                "level_distribution": dict(level_counter.most_common()),
                "detected_format": log_format,
            },
            "levels": dict(level_counter.most_common()),
        }

    def _parse_line(self, line: str, line_num: int) -> Optional[Dict[str, Any]]:
        """Parse a single log line into a structured entry.

        Args:
            line: A single log line.
            line_num: Line number (1-based).

        Returns:
            Dictionary with parsed entry fields, or None if not parseable.
        """
        line = line.strip()
        if not line:
            return None

        entry: Dict[str, Any] = {"line_number": line_num, "raw": line}

        for pattern in self.ENTRY_PATTERNS:
            match = pattern.match(line)
            if match:
                groups = match.groups()
                self._fill_entry(entry, groups, pattern)
                return entry

        # No pattern matched - store as plain message
        entry["message"] = line
        entry["level"] = self._guess_level(line)
        return entry

    def _fill_entry(
        self,
        entry: Dict[str, Any],
        groups: tuple,
        pattern: re.Pattern,
    ) -> None:
        """Fill entry fields from regex match groups.

        Args:
            entry: Entry dictionary to fill.
            groups: Regex match groups.
            pattern: The pattern that matched.
        """
        num_groups = len(groups)

        if num_groups >= 4:
            # Python logging format: timestamp, extra, level, message
            entry["timestamp"] = groups[0]
            entry["level"] = groups[2]
            entry["message"] = groups[3]
        elif num_groups >= 3:
            # Syslog format: timestamp, host, process, pid, message
            entry["timestamp"] = groups[0]
            entry["host"] = groups[1]
            entry["process"] = groups[2]
            if num_groups >= 5:
                entry["pid"] = groups[3]
                entry["message"] = groups[4]
            else:
                entry["message"] = groups[2]
        elif num_groups >= 2:
            # Standard format: timestamp, level, message
            entry["timestamp"] = groups[0]
            entry["level"] = groups[1]
            entry["message"] = groups[2] if len(groups) > 2 else ""
        elif num_groups >= 1:
            # Simple format: level, message
            entry["level"] = groups[0]
            entry["message"] = groups[1] if len(groups) > 1 else ""

    def _guess_level(self, line: str) -> str:
        """Guess log level from line content.

        Args:
            line: Log line text.

        Returns:
            Guessed level string or empty.
        """
        upper = line.upper()
        for level in self.LOG_LEVELS:
            if level in upper:
                return level
        return ""

    def _detect_format(self, lines: List[str]) -> str:
        """Detect the log format from sample lines.

        Args:
            lines: All log lines.

        Returns:
            Detected format name string.
        """
        sample = [l.strip() for l in lines[:20] if l.strip()]
        if not sample:
            return "unknown"

        # Check for known patterns
        for line in sample:
            if re.match(r"^\w{3}\s+\d{1,2}\s+\d{2}:\d{2}:\d{2}", line):
                return "syslog"
            if re.match(r"^\d{2}/\w{3}/\d{4}", line):
                return "apache"
            if re.match(r"^\d{4}-\d{2}-\d{2}", line):
                return "iso8601"

        return "generic"
