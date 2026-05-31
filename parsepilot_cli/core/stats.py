"""File and content statistics engine.

Provides statistical analysis of files and parsed content including
line counts, word counts, character frequency, and structure analysis.
"""

import os
import re
from collections import Counter
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple


@dataclass
class FileStats:
    """Statistical summary of a file.

    Attributes:
        filepath: Path to the analyzed file.
        size_bytes: File size in bytes.
        line_count: Number of lines.
        word_count: Estimated word count.
        char_count: Total character count.
        blank_lines: Number of blank/empty lines.
        comment_lines: Number of comment lines.
        encoding: Detected encoding.
        format_name: Detected format.
        top_words: Most frequent words.
        char_frequency: Character frequency distribution.
    """

    filepath: str = ""
    size_bytes: int = 0
    line_count: int = 0
    word_count: int = 0
    char_count: int = 0
    blank_lines: int = 0
    comment_lines: int = 0
    encoding: str = "utf-8"
    format_name: str = "unknown"
    top_words: List[Tuple[str, int]] = field(default_factory=list)
    char_frequency: Dict[str, int] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert stats to a dictionary.

        Returns:
            Dictionary representation of the stats.
        """
        return {
            "filepath": self.filepath,
            "size_bytes": self.size_bytes,
            "line_count": self.line_count,
            "word_count": self.word_count,
            "char_count": self.char_count,
            "blank_lines": self.blank_lines,
            "comment_lines": self.comment_lines,
            "encoding": self.encoding,
            "format": self.format_name,
            "top_words": self.top_words[:20],
            "char_frequency": dict(list(self.char_frequency.items())[:20]),
        }


@dataclass
class BatchStats:
    """Aggregated statistics for a batch of files.

    Attributes:
        total_files: Total number of files processed.
        total_size: Total size in bytes.
        total_lines: Total line count across all files.
        format_distribution: Count of files per format.
        encoding_distribution: Count of files per encoding.
        errors: List of files that failed to process.
        processing_time: Total processing time in seconds.
    """

    total_files: int = 0
    total_size: int = 0
    total_lines: int = 0
    format_distribution: Dict[str, int] = field(default_factory=dict)
    encoding_distribution: Dict[str, int] = field(default_factory=dict)
    errors: List[str] = field(default_factory=list)
    processing_time: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        """Convert batch stats to a dictionary.

        Returns:
            Dictionary representation of batch stats.
        """
        return {
            "total_files": self.total_files,
            "total_size": self.total_size,
            "total_lines": self.total_lines,
            "format_distribution": self.format_distribution,
            "encoding_distribution": self.encoding_distribution,
            "errors": self.errors,
            "processing_time": self.processing_time,
        }


class StatsEngine:
    """Engine for computing file and content statistics.

    Usage:
        engine = StatsEngine()
        stats = engine.analyze_file("config.json")
        batch_stats = engine.analyze_batch(["a.json", "b.yaml", "c.toml"])
    """

    # Common comment patterns across languages
    COMMENT_PATTERNS: List[re.Pattern] = [
        re.compile(r"^\s*#"),           # Python, shell, YAML, TOML
        re.compile(r"^\s*//"),          # C, Java, JS, Go
        re.compile(r"^\s*/\*"),         # C-style block start
        re.compile(r"^\s*\*"),          # C-style block continuation
        re.compile(r"^\s*\*/"),         # C-style block end
        re.compile(r"^\s*;"),           # INI, assembly
        re.compile(r"^\s*--"),          # SQL, Lua, Haskell
        re.compile(r"^\s*<!--"),        # HTML, XML
        re.compile(r"^\s*\%"),          # TeX, MATLAB
    ]

    # Word splitting pattern
    WORD_PATTERN = re.compile(r"\b\w+\b")

    def __init__(self) -> None:
        """Initialize the statistics engine."""
        pass

    def analyze_file(self, filepath: str) -> FileStats:
        """Analyze a single file and compute statistics.

        Args:
            filepath: Path to the file to analyze.

        Returns:
            FileStats object with computed statistics.
        """
        from parsepilot_cli.core.encoder import EncodingDetector
        from parsepilot_cli.core.detector import FileDetector

        stats = FileStats(filepath=filepath)

        if not os.path.isfile(filepath):
            return stats

        # File size
        stats.size_bytes = os.path.getsize(filepath)

        # Read and detect encoding
        enc_detector = EncodingDetector()
        try:
            with open(filepath, "rb") as fh:
                raw_bytes = fh.read()
            content, encoding = enc_detector.detect_and_decode(raw_bytes)
            stats.encoding = encoding
        except OSError:
            return stats

        # Detect format
        detector = FileDetector()
        stats.format_name = detector.detect(filepath)

        # Line analysis
        lines = content.split("\n")
        stats.line_count = len(lines)
        stats.char_count = len(content)

        # Blank lines
        stats.blank_lines = sum(1 for line in lines if not line.strip())

        # Comment lines
        stats.comment_lines = self._count_comments(lines)

        # Word count
        all_words = self.WORD_PATTERN.findall(content)
        stats.word_count = len(all_words)

        # Top words
        word_counter = Counter(w.lower() for w in all_words if len(w) > 1)
        stats.top_words = word_counter.most_common(20)

        # Character frequency (printable characters only)
        char_counter = Counter(c for c in content if c.isprintable())
        stats.char_frequency = dict(char_counter.most_common(20))

        return stats

    def analyze_batch(self, filepaths: List[str]) -> BatchStats:
        """Analyze a batch of files and compute aggregated statistics.

        Args:
            filepaths: List of file paths to analyze.

        Returns:
            BatchStats object with aggregated statistics.
        """
        import time

        batch = BatchStats()
        start_time = time.monotonic()

        for filepath in filepaths:
            try:
                stats = self.analyze_file(filepath)
                batch.total_files += 1
                batch.total_size += stats.size_bytes
                batch.total_lines += stats.line_count

                # Format distribution
                fmt = stats.format_name
                batch.format_distribution[fmt] = batch.format_distribution.get(fmt, 0) + 1

                # Encoding distribution
                enc = stats.encoding
                batch.encoding_distribution[enc] = batch.encoding_distribution.get(enc, 0) + 1

            except Exception as exc:
                batch.errors.append(f"{filepath}: {exc}")

        batch.processing_time = time.monotonic() - start_time
        return batch

    def search_content(
        self,
        content: str,
        pattern: str,
        case_sensitive: bool = False,
        regex: bool = False,
        max_results: int = 100,
    ) -> List[Dict[str, Any]]:
        """Search for a pattern in content and return matching lines.

        Args:
            content: Text content to search.
            pattern: Search pattern string or regex.
            case_sensitive: Whether search is case sensitive.
            regex: Whether pattern is a regular expression.
            max_results: Maximum number of results to return.

        Returns:
            List of match dictionaries with line number and content.
        """
        results: List[Dict[str, Any]] = []
        lines = content.split("\n")

        flags = 0 if case_sensitive else re.IGNORECASE

        if regex:
            try:
                compiled = re.compile(pattern, flags)
            except re.error as exc:
                raise ValueError(f"Invalid regex pattern: {exc}") from exc
        else:
            escaped = re.escape(pattern)
            compiled = re.compile(escaped, flags)

        for line_num, line in enumerate(lines, start=1):
            if compiled.search(line):
                results.append({
                    "line_number": line_num,
                    "content": line,
                    "matches": compiled.findall(line),
                })
                if len(results) >= max_results:
                    break

        return results

    def _count_comments(self, lines: List[str]) -> int:
        """Count lines that appear to be comments.

        Args:
            lines: List of text lines.

        Returns:
            Number of comment lines.
        """
        count = 0
        for line in lines:
            stripped = line.strip()
            if not stripped:
                continue
            for pattern in self.COMMENT_PATTERNS:
                if pattern.match(stripped):
                    count += 1
                    break
        return count
