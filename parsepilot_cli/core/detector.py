"""File format auto-detection engine.

Detects file types using a combination of file extension mapping and
magic bytes (file signature) analysis for reliable identification.
"""

import os
from typing import Dict, List, Optional, Tuple


# Magic bytes signatures for binary format detection
# Format: {format_name: [(magic_bytes, offset), ...]}
MAGIC_SIGNATURES: Dict[str, List[Tuple[bytes, int]]] = {
    "pdf": [(b"%PDF-", 0)],
    "zip": [(b"PK\x03\x04", 0), (b"PK\x05\x06", 0)],
    "gzip": [(b"\x1f\x8b", 0)],
    "png": [(b"\x89PNG\r\n\x1a\n", 0)],
    "jpeg": [(b"\xff\xd8\xff", 0)],
    "gif": [(b"GIF87a", 0), (b"GIF89a", 0)],
    "bmp": [(b"BM", 0)],
    "ico": [(b"\x00\x00\x01\x00", 0)],
    "tiff": [(b"II\x2a\x00", 0), (b"MM\x00\x2a", 0)],
    "webp": [(b"RIFF", 0), (b"WEBP", 8)],
    "mp3": [(b"\xff\xfb", 0), (b"\xff\xf3", 0), (b"\xff\xf2", 0), (b"ID3", 0)],
    "mp4": [(b"ftyp", 4)],
    "avi": [(b"RIFF", 0), (b"AVI ", 8)],
    "exe": [(b"MZ", 0)],
    "elf": [(b"\x7fELF", 0)],
    "macho": [(b"\xfe\xed\xfa\xce", 0), (b"\xfe\xed\xfa\xcf", 0), (b"\xce\xfa\xed\xfe", 0)],
    "java_class": [(b"\xca\xfe\xba\xbe", 0)],
    "sqlite": [(b"SQLite format 3\x00", 0)],
    "bson": [(b"\x16\x00\x00\x00", 0)],
    "msgpack": [(b"\x93", 0)],
}

# Extension to format name mapping
# Supports 30+ formats
EXTENSION_MAP: Dict[str, str] = {
    # Data serialization
    ".json": "json",
    ".jsonl": "jsonl",
    ".json5": "json",
    ".yaml": "yaml",
    ".yml": "yaml",
    ".toml": "toml",
    ".xml": "xml",
    ".xsl": "xml",
    ".xslt": "xml",
    ".xsd": "xml",
    ".svg": "xml",
    ".plist": "xml",
    # Tabular data
    ".csv": "csv",
    ".tsv": "csv",
    ".psv": "csv",
    # Configuration
    ".ini": "ini",
    ".cfg": "ini",
    ".conf": "ini",
    ".properties": "properties",
    ".env": "env",
    # Markup
    ".html": "html",
    ".htm": "html",
    ".xhtml": "html",
    ".md": "markdown",
    ".markdown": "markdown",
    ".rst": "text",
    ".txt": "text",
    ".log": "log",
    # Data formats
    ".kv": "kv",
    # Programming
    ".py": "text",
    ".js": "text",
    ".ts": "text",
    ".java": "text",
    ".c": "text",
    ".cpp": "text",
    ".h": "text",
    ".hpp": "text",
    ".cs": "text",
    ".go": "text",
    ".rs": "text",
    ".rb": "text",
    ".php": "text",
    ".sh": "text",
    ".bash": "text",
    ".zsh": "text",
    ".fish": "text",
    ".ps1": "text",
    ".bat": "text",
    ".cmd": "text",
    ".sql": "text",
    # Web
    ".css": "text",
    ".scss": "text",
    ".less": "text",
    ".vue": "text",
    ".jsx": "text",
    ".tsx": "text",
    # Shell/DevOps
    ".dockerfile": "text",
    ".makefile": "text",
    ".cmake": "text",
    # Documents
    ".pdf": "binary",
    ".doc": "binary",
    ".docx": "binary",
    ".xls": "binary",
    ".xlsx": "binary",
    ".ppt": "binary",
    ".pptx": "binary",
    # Archives
    ".zip": "binary",
    ".tar": "binary",
    ".gz": "binary",
    ".bz2": "binary",
    ".xz": "binary",
    ".7z": "binary",
    ".rar": "binary",
    # Images
    ".png": "binary",
    ".jpg": "binary",
    ".jpeg": "binary",
    ".gif": "binary",
    ".bmp": "binary",
    ".ico": "binary",
    ".webp": "binary",
    ".tiff": "binary",
    ".tif": "binary",
    ".svg": "xml",
}

# Content-based detection patterns for text formats
CONTENT_PATTERNS: Dict[str, List[str]] = {
    "json": [
        '{"', '["',
    ],
    "yaml": [
        "---",
        " - ",
        ": ",
    ],
    "toml": [
        "[",  # TOML sections
    ],
    "ini": [
        "[",
    ],
    "csv": [
        ",",  # Comma-separated
    ],
    "properties": [
        "=",  # key=value
    ],
    "env": [
        "export ",
        "=",
    ],
    "html": [
        "<!DOCTYPE", "<html", "<HTML", "<head", "<HEAD", "<body", "<BODY",
        "<div", "<DIV", "<span", "<SPAN",
    ],
    "xml": [
        '<?xml',
    ],
    "markdown": [
        "# ", "## ", "### ", "- [", "* [", "```", "> ",
    ],
}


class FileDetector:
    """Detects file format using extension and magic byte analysis.

    Usage:
        detector = FileDetector()
        fmt = detector.detect("config.json")
        fmt = detector.detect_by_content(raw_bytes)
    """

    def __init__(self) -> None:
        """Initialize the file detector."""
        self._extension_map: Dict[str, str] = dict(EXTENSION_MAP)
        self._magic_signatures: Dict[str, List[Tuple[bytes, int]]] = dict(MAGIC_SIGNATURES)

    def detect(self, filepath: str) -> str:
        """Detect file format from filepath.

        First tries extension-based detection, then falls back to
        magic byte analysis if the file exists and is readable.

        Args:
            filepath: Path to the file to detect.

        Returns:
            Detected format string (e.g., "json", "yaml", "binary").
        """
        # Try extension-based detection first
        ext = self._get_extension(filepath)
        if ext and ext.lower() in self._extension_map:
            return self._extension_map[ext.lower()]

        # Try magic byte detection for files without known extensions
        if os.path.isfile(filepath):
            try:
                with open(filepath, "rb") as fh:
                    header = fh.read(512)
                return self.detect_by_content(header)
            except OSError:
                pass

        return "unknown"

    def detect_by_content(self, raw_bytes: bytes) -> str:
        """Detect file format from raw byte content using magic signatures.

        Args:
            raw_bytes: The first bytes of the file content.

        Returns:
            Detected format string.
        """
        if not raw_bytes:
            return "unknown"

        # Check binary magic signatures first
        for fmt_name, signatures in self._magic_signatures.items():
            for magic, offset in signatures:
                if len(raw_bytes) > offset + len(magic):
                    if raw_bytes[offset: offset + len(magic)] == magic:
                        return "binary" if fmt_name not in self._extension_map else self._extension_map.get(f".{fmt_name}", "binary")

        # For text files, try content pattern matching
        try:
            text = raw_bytes.decode("utf-8", errors="ignore")
            return self._detect_text_format(text)
        except Exception:
            return "unknown"

    def detect_text_format(self, text: str) -> str:
        """Detect text format from decoded content string.

        Args:
            text: Decoded text content.

        Returns:
            Detected format string.
        """
        lines = text.strip().split("\n")
        if not lines:
            return "text"

        first_line = lines[0].strip()
        first_chars = first_line[:20] if len(first_line) >= 20 else first_line

        # JSON detection
        if first_chars.startswith(("{", "[")):
            try:
                import json
                json.loads(text)
                return "json"
            except (json.JSONDecodeError, ValueError):
                pass

        # XML detection
        if first_chars.startswith("<?xml") or first_chars.startswith("<"):
            if "<" in first_line and ">" in first_line:
                return "xml"

        # HTML detection
        lower_first = first_line.lower()
        if lower_first.startswith("<!doctype") or lower_first.startswith("<html"):
            return "html"
        if "<html" in lower_first or "<body" in lower_first or "<div" in lower_first:
            return "html"

        # YAML detection
        if first_line.startswith("---") or first_line.startswith("..."):
            return "yaml"

        # TOML detection
        if first_line.startswith("[") and "]" in first_line:
            # Could be INI or TOML; check for TOML-style values
            for line in lines[:10]:
                if "=" in line and not line.strip().startswith("#"):
                    key_part = line.split("=")[0].strip()
                    if "." in key_part:
                        return "toml"
                    if key_part.startswith("["):
                        return "ini"
            return "ini"

        # INI detection
        if first_line.startswith("[") and first_line.endswith("]"):
            return "ini"

        # Properties detection
        if "=" in first_line and not first_line.startswith("#"):
            parts = first_line.split("=", 1)
            if len(parts) == 2 and parts[0].strip():
                return "properties"

        # CSV detection
        if "," in first_line and first_line.count(",") >= 1:
            # Check if multiple lines have consistent comma counts
            comma_counts = [line.count(",") for line in lines[:5] if line.strip()]
            if comma_counts and len(set(comma_counts)) == 1 and comma_counts[0] > 0:
                return "csv"

        # ENV detection
        if first_line.startswith("export ") or (
            "=" in first_line and not first_line.startswith("#") and
            " " not in first_line.split("=", 1)[0]
        ):
            return "env"

        # Markdown detection
        md_indicators = ["# ", "## ", "### ", "- ", "* ", "> ", "```", "- [ ] ", "- [x] "]
        for indicator in md_indicators:
            if first_line.startswith(indicator):
                return "markdown"

        # Log detection
        log_patterns = [
            " [", "ERROR", "WARN", "INFO", "DEBUG", "TRACE",
            " [INFO]", " [WARN]", " [ERROR]", " [DEBUG]",
            "T:", "D:", "I:", "W:", "E:", "F:",
        ]
        for pattern in log_patterns:
            if pattern in first_line:
                return "log"

        # KV detection
        if ":" in first_line and not first_line.startswith("#"):
            parts = first_line.split(":", 1)
            if len(parts) == 2 and parts[0].strip() and not parts[0].strip().startswith("<"):
                return "kv"

        return "text"

    def _get_extension(self, filepath: str) -> str:
        """Extract the file extension from a filepath.

        Args:
            filepath: The file path string.

        Returns:
            The extension including the dot (e.g., ".json"), or empty string.
        """
        basename = os.path.basename(filepath)
        # Handle compound extensions like .tar.gz
        if "." in basename:
            return "." + basename.rsplit(".", 1)[-1]
        return ""

    def list_formats(self) -> List[str]:
        """Return a list of all supported format names.

        Returns:
            Sorted list of unique format names.
        """
        formats = set(self._extension_map.values())
        return sorted(formats)

    def list_extensions(self) -> Dict[str, List[str]]:
        """Return a mapping of format names to their supported extensions.

        Returns:
            Dictionary mapping format names to lists of extensions.
        """
        result: Dict[str, List[str]] = {}
        for ext, fmt in self._extension_map.items():
            if fmt not in result:
                result[fmt] = []
            result[fmt].append(ext)
        return result
