"""Character encoding auto-detection engine.

Detects text file encoding using BOM (Byte Order Mark) analysis and
character frequency heuristics. Supports common CJK and Western encodings
without any external dependencies.
"""

import collections
from typing import List, Optional, Tuple


# BOM signatures: (bom_bytes, encoding_name, bom_length)
BOM_SIGNATURES: List[Tuple[bytes, str, int]] = [
    # UTF-8 with BOM
    (b"\xef\xbb\xbf", "utf-8-sig", 3),
    # UTF-16 Big Endian
    (b"\xfe\xff", "utf-16-be", 2),
    # UTF-16 Little Endian
    (b"\xff\xfe", "utf-16-le", 2),
    # UTF-32 Big Endian
    (b"\x00\x00\xfe\xff", "utf-32-be", 4),
    # UTF-32 Little Endian
    (b"\xff\xfe\x00\x00", "utf-32-le", 4),
    # UTF-7
    (b"\x2b\x2f\x76", "utf-7", 3),
    # UTF-1
    (b"\xf7\x64\x4c", "utf-1", 3),
]

# Character frequency profiles for common encodings
# These are approximate byte-value frequency ranges for each encoding
ENCODING_PROFILES: dict = {
    "utf-8": {
        "valid_byte_range": range(0, 256),
        "multi_byte_markers": [0xC0, 0xC1, 0xC2, 0xC3, 0xC4, 0xC5, 0xC6, 0xC7,
                               0xC8, 0xC9, 0xCA, 0xCB, 0xCC, 0xCD, 0xCE, 0xCF,
                               0xD0, 0xD1, 0xD2, 0xD3, 0xD4, 0xD5, 0xD6, 0xD7,
                               0xD8, 0xD9, 0xDA, 0xDB, 0xDC, 0xDD, 0xDE, 0xDF,
                               0xE0, 0xE1, 0xE2, 0xE3, 0xE4, 0xE5, 0xE6, 0xE7,
                               0xE8, 0xE9, 0xEA, 0xEB, 0xEC, 0xED, 0xEE, 0xEF,
                               0xF0, 0xF1, 0xF2, 0xF3, 0xF4],
        "continuation_bytes": range(0x80, 0xC0),
    },
    "gbk": {
        "lead_byte_range": range(0x81, 0xFE),
        "trail_byte_range": range(0x40, 0xFF),
    },
    "gb2312": {
        "lead_byte_range": range(0xA1, 0xF7),
        "trail_byte_range": range(0xA1, 0xFE),
    },
    "gb18030": {
        "lead_byte_range": range(0x81, 0xFE),
        "trail_byte_range": range(0x30, 0x39),  # 4-byte sequences
    },
    "big5": {
        "lead_byte_range": range(0xA1, 0xF9),
        "trail_byte_range": range(0x40, 0x7E),
    },
    "shift_jis": {
        "lead_byte_range": range(0x81, 0x9F),
        "trail_byte_range": range(0x40, 0xFC),
    },
    "euc_jp": {
        "lead_byte_range": range(0xA1, 0xFE),
        "trail_byte_range": range(0xA1, 0xFE),
    },
}

# Common ASCII character frequency (for validation)
ASCII_PRINTABLE = set(range(0x20, 0x7F)) | {0x09, 0x0A, 0x0D}


class EncodingDetector:
    """Detects character encoding of byte content.

    Uses a multi-stage detection strategy:
    1. BOM (Byte Order Mark) detection
    2. UTF-8 validity check
    3. Frequency analysis for CJK encodings
    4. Fallback to common defaults

    Usage:
        detector = EncodingDetector()
        encoding = detector.detect(raw_bytes)
    """

    def __init__(self, default_encoding: str = "utf-8") -> None:
        """Initialize the encoding detector.

        Args:
            default_encoding: Fallback encoding when detection fails.
        """
        self._default = default_encoding

    def detect(self, raw_bytes: bytes) -> str:
        """Detect the encoding of raw byte content.

        Args:
            raw_bytes: The raw byte content to analyze.

        Returns:
            Detected encoding name string.
        """
        if not raw_bytes:
            return self._default

        # Stage 1: Check for BOM
        bom_encoding = self._detect_bom(raw_bytes)
        if bom_encoding:
            return bom_encoding

        # Stage 2: Check if valid UTF-8
        if self._is_valid_utf8(raw_bytes):
            return "utf-8"

        # Stage 3: Frequency analysis for CJK encodings
        cjk_encoding = self._detect_cjk_encoding(raw_bytes)
        if cjk_encoding:
            return cjk_encoding

        # Stage 4: Try ISO-8859-1 / Windows-1252
        if self._is_valid_latin1(raw_bytes):
            return "windows-1252"

        # Stage 5: Fallback
        return self._default

    def detect_and_decode(self, raw_bytes: bytes) -> Tuple[str, str]:
        """Detect encoding and decode bytes to string.

        Args:
            raw_bytes: The raw byte content.

        Returns:
            Tuple of (decoded_text, detected_encoding).
        """
        encoding = self.detect(raw_bytes)
        try:
            decoded = raw_bytes.decode(encoding, errors="replace")
        except (LookupError, UnicodeDecodeError):
            decoded = raw_bytes.decode(self._default, errors="replace")
            encoding = self._default
        return decoded, encoding

    def _detect_bom(self, data: bytes) -> Optional[str]:
        """Check for BOM (Byte Order Mark) at the start of data.

        Args:
            data: Raw byte content.

        Returns:
            Encoding name if BOM found, None otherwise.
        """
        for bom_bytes, encoding, length in BOM_SIGNATURES:
            if data[:length] == bom_bytes:
                return encoding
        return None

    def _is_valid_utf8(self, data: bytes) -> bool:
        """Check if data is valid UTF-8 encoded text.

        Args:
            data: Raw byte content.

        Returns:
            True if data is valid UTF-8.
        """
        try:
            data.decode("utf-8")
            return True
        except UnicodeDecodeError:
            return False

    def _detect_cjk_encoding(self, data: bytes) -> Optional[str]:
        """Detect CJK encoding using frequency analysis.

        Tests GBK, GB2312, GB18030, Big5, Shift-JIS, and EUC-JP
        by attempting to decode and checking for valid character sequences.

        Args:
            data: Raw byte content.

        Returns:
            Encoding name if a CJK encoding matches, None otherwise.
        """
        # Check if content is mostly ASCII (unlikely to be CJK)
        ascii_ratio = self._ascii_ratio(data)
        if ascii_ratio > 0.95:
            return None

        # Score each CJK encoding
        scores: dict = {}
        candidates = [
            ("gbk", "gbk"),
            ("gb2312", "gb2312"),
            ("gb18030", "gb18030"),
            ("big5", "big5"),
            ("shift_jis", "shift_jis"),
            ("euc_jp", "euc_jp"),
        ]

        for name, encoding in candidates:
            score = self._score_encoding(data, encoding)
            if score is not None:
                scores[name] = score

        if not scores:
            return None

        # Return the encoding with the highest score
        best = max(scores, key=scores.get)  # type: ignore[arg-type]
        return best if scores[best] > 0.5 else None

    def _score_encoding(self, data: bytes, encoding: str) -> Optional[float]:
        """Score how well data matches a given encoding.

        Args:
            data: Raw byte content.
            encoding: Encoding name to test.

        Returns:
            Confidence score between 0.0 and 1.0, or None if decode fails.
        """
        try:
            decoded = data.decode(encoding, errors="strict")
        except (UnicodeDecodeError, LookupError):
            return None

        if not decoded:
            return 0.0

        # Count non-ASCII characters (indicates multi-byte encoding usage)
        non_ascii = sum(1 for c in decoded if ord(c) > 127)
        total = len(decoded)

        if total == 0:
            return 0.0

        # High ratio of non-ASCII suggests correct CJK encoding
        non_ascii_ratio = non_ascii / total

        # Check for replacement characters (U+FFFD)
        replacement_count = decoded.count("\ufffd")
        if replacement_count > 0:
            return max(0.0, non_ascii_ratio - replacement_count / total)

        return non_ascii_ratio

    def _is_valid_latin1(self, data: bytes) -> bool:
        """Check if data can be decoded as Latin-1/Windows-1252.

        Latin-1 (ISO-8859-1) accepts all single-byte values 0x00-0xFF,
        so this always returns True. We check for common Windows-1252
        specific byte ranges instead.

        Args:
            data: Raw byte content.

        Returns:
            True if data is likely Latin-1 or Windows-1252.
        """
        try:
            data.decode("windows-1252")
            return True
        except (UnicodeDecodeError, LookupError):
            return False

    def _ascii_ratio(self, data: bytes) -> float:
        """Calculate the ratio of ASCII bytes in the data.

        Args:
            data: Raw byte content.

        Returns:
            Ratio of ASCII bytes (0.0 to 1.0).
        """
        if not data:
            return 1.0
        ascii_count = sum(1 for b in data if b in ASCII_PRINTABLE)
        return ascii_count / len(data)
