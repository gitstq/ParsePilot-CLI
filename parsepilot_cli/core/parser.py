"""Unified parsing engine with registry pattern.

Provides the base parser class, result container, and a registry system
that allows individual format parsers to self-register via decorators.
"""

import os
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Type


# Global parser registry: format_name -> parser class
_PARSER_REGISTRY: Dict[str, Type["BaseParser"]] = {}


def register_parser(format_name: str, extensions: Optional[List[str]] = None) -> Callable:
    """Decorator to register a parser class for a specific format.

    Args:
        format_name: The format identifier (e.g., "json", "yaml").
        extensions: Optional list of file extensions this parser handles.

    Returns:
        Decorator function that registers the class.

    Example:
        @register_parser("json", [".json", ".jsonl"])
        class JsonParser(BaseParser):
            ...
    """
    def decorator(cls: Type["BaseParser"]) -> Type["BaseParser"]:
        cls.format_name = format_name
        cls.extensions = extensions or []
        _PARSER_REGISTRY[format_name] = cls
        return cls
    return decorator


@dataclass
class ParseResult:
    """Unified result container for all parser outputs.

    Attributes:
        format_name: The detected or specified format name.
        filepath: Source file path, if applicable.
        data: Parsed data as a Python object (dict, list, etc.).
        metadata: Additional metadata about the parsed content.
        errors: List of error messages encountered during parsing.
        encoding: Detected character encoding of the source file.
        parse_time: Time taken to parse in seconds.
        success: Whether parsing completed without errors.
    """

    format_name: str = "unknown"
    filepath: str = ""
    data: Any = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    errors: List[str] = field(default_factory=list)
    encoding: str = "utf-8"
    parse_time: float = 0.0
    success: bool = True

    def to_dict(self) -> Dict[str, Any]:
        """Convert the parse result to a plain dictionary.

        Returns:
            Dictionary representation of the result.
        """
        return {
            "format": self.format_name,
            "filepath": self.filepath,
            "data": self._serialize_data(self.data),
            "metadata": self.metadata,
            "errors": self.errors,
            "encoding": self.encoding,
            "parse_time": self.parse_time,
            "success": self.success,
        }

    @staticmethod
    def _serialize_data(data: Any) -> Any:
        """Recursively serialize parsed data to JSON-compatible types.

        Args:
            data: The data to serialize.

        Returns:
            JSON-compatible representation.
        """
        if data is None:
            return None
        if isinstance(data, (str, int, float, bool)):
            return data
        if isinstance(data, dict):
            return {str(k): ParseResult._serialize_data(v) for k, v in data.items()}
        if isinstance(data, (list, tuple)):
            return [ParseResult._serialize_data(item) for item in data]
        if isinstance(data, set):
            return [ParseResult._serialize_data(item) for item in data]
        return str(data)


class BaseParser:
    """Abstract base class for all format parsers.

    Subclasses must implement the parse() method and should be decorated
    with @register_parser to be included in the registry.

    Attributes:
        format_name: Format identifier string.
        extensions: List of file extensions this parser handles.
    """

    format_name: str = "unknown"
    extensions: List[str] = []

    def parse(self, content: str) -> Any:
        """Parse content string and return structured data.

        Args:
            content: The text content to parse.

        Returns:
            Parsed data as a Python object.

        Raises:
            NotImplementedError: Subclasses must override this method.
        """
        raise NotImplementedError(f"{self.__class__.__name__}.parse() not implemented")

    def validate(self, content: str) -> bool:
        """Check if content is valid for this parser's format.

        Args:
            content: The text content to validate.

        Returns:
            True if content appears to be valid for this format.
        """
        try:
            self.parse(content)
            return True
        except Exception:
            return False

    def __repr__(self) -> str:
        """Return string representation of the parser."""
        exts = ", ".join(self.extensions) if self.extensions else "none"
        return f"{self.__class__.__name__}(format={self.format_name}, extensions=[{exts}])"


class ParseEngine:
    """Unified parsing engine that dispatches to registered parsers.

    Automatically selects the correct parser based on format name
    and handles errors gracefully.

    Usage:
        engine = ParseEngine()
        result = engine.parse_file("config.json")
        result = engine.parse_content(content, "json")
    """

    def __init__(self) -> None:
        """Initialize the parse engine and load all registered parsers."""
        self._parsers: Dict[str, BaseParser] = {}
        self._load_parsers()

    def _load_parsers(self) -> None:
        """Instantiate all registered parsers.

        Triggers import of parser modules to ensure registration.
        """
        # Import all parser modules to trigger @register_parser decorators
        from parsepilot_cli.core.parsers import (  # noqa: F401
            json_parser,
            yaml_parser,
            toml_parser,
            xml_parser,
            csv_parser,
            ini_parser,
            html_parser,
            markdown_parser,
            text_parser,
            log_parser,
            env_parser,
            kv_parser,
            properties_parser,
        )

        for format_name, parser_cls in _PARSER_REGISTRY.items():
            try:
                self._parsers[format_name] = parser_cls()
            except Exception:
                pass

    def parse_file(
        self,
        filepath: str,
        encoding: str = "auto",
        format_hint: Optional[str] = None,
    ) -> ParseResult:
        """Parse a file and return a structured result.

        Args:
            filepath: Path to the file to parse.
            encoding: Character encoding, "auto" for detection.
            format_hint: Optional format override.

        Returns:
            ParseResult containing parsed data and metadata.
        """
        from parsepilot_cli.core.encoder import EncodingDetector
        from parsepilot_cli.core.detector import FileDetector

        result = ParseResult(filepath=filepath)

        # Read file content
        try:
            with open(filepath, "rb") as fh:
                raw_bytes = fh.read()
        except OSError as exc:
            result.success = False
            result.errors.append(f"Failed to read file: {exc}")
            return result

        # Detect encoding
        if encoding == "auto":
            enc_detector = EncodingDetector()
            content, detected_enc = enc_detector.detect_and_decode(raw_bytes)
            result.encoding = detected_enc
        else:
            try:
                content = raw_bytes.decode(encoding)
                result.encoding = encoding
            except (UnicodeDecodeError, LookupError) as exc:
                result.success = False
                result.errors.append(f"Encoding error: {exc}")
                result.data = raw_bytes.decode("utf-8", errors="replace")
                return result

        # Detect format
        if format_hint:
            result.format_name = format_hint
        else:
            detector = FileDetector()
            result.format_name = detector.detect(filepath)

        # Parse content
        start_time = time.monotonic()
        try:
            parser = self._parsers.get(result.format_name)
            if parser:
                result.data = parser.parse(content)
            else:
                # Fall back to text parser
                text_parser = self._parsers.get("text")
                if text_parser:
                    result.data = text_parser.parse(content)
                else:
                    result.data = content
                result.metadata["warning"] = f"No parser for format '{result.format_name}', using text parser"
        except Exception as exc:
            result.success = False
            result.errors.append(f"Parse error: {exc}")
            result.data = content
        finally:
            result.parse_time = time.monotonic() - start_time

        # Populate metadata
        result.metadata["file_size"] = len(raw_bytes)
        result.metadata["line_count"] = content.count("\n") + (1 if content and not content.endswith("\n") else 0)
        result.metadata["char_count"] = len(content)

        return result

    def parse_content(
        self,
        content: str,
        format_name: str,
        encoding: str = "utf-8",
    ) -> ParseResult:
        """Parse a content string with the specified format.

        Args:
            content: Text content to parse.
            format_name: Target format name.
            encoding: Source encoding name.

        Returns:
            ParseResult containing parsed data and metadata.
        """
        result = ParseResult(format_name=format_name, encoding=encoding)

        start_time = time.monotonic()
        try:
            parser = self._parsers.get(format_name)
            if parser:
                result.data = parser.parse(content)
            else:
                result.success = False
                result.errors.append(f"No parser registered for format '{format_name}'")
                result.data = content
        except Exception as exc:
            result.success = False
            result.errors.append(f"Parse error: {exc}")
            result.data = content
        finally:
            result.parse_time = time.monotonic() - start_time

        result.metadata["char_count"] = len(content)
        result.metadata["line_count"] = content.count("\n") + (1 if content and not content.endswith("\n") else 0)

        return result

    def get_registered_formats(self) -> List[str]:
        """Return a list of all registered parser format names.

        Returns:
            Sorted list of format names.
        """
        return sorted(self._parsers.keys())

    def get_parser(self, format_name: str) -> Optional[BaseParser]:
        """Get a parser instance by format name.

        Args:
            format_name: The format identifier.

        Returns:
            Parser instance or None if not registered.
        """
        return self._parsers.get(format_name)
