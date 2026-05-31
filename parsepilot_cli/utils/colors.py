"""Cross-platform ANSI color support for terminal output.

Provides color and style constants that work on both Unix and Windows terminals.
Automatically enables ANSI support on Windows 10+ via the Windows API.
"""

import os
import platform
import sys
from typing import Optional


def _enable_windows_ansi() -> bool:
    """Enable ANSI escape sequence support on Windows.

    Returns:
        True if ANSI was successfully enabled or was already available.
    """
    if platform.system() != "Windows":
        return True
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32  # type: ignore[attr-defined]
        # STD_OUTPUT_HANDLE = -11
        handle = kernel32.GetStdHandle(-11)
        # ENABLE_VIRTUAL_TERMINAL_PROCESSING = 0x0004
        mode = ctypes.c_ulong()
        kernel32.GetConsoleMode(handle, ctypes.byref(mode))
        kernel32.SetConsoleMode(handle, mode.value | 0x0004)
        return True
    except Exception:
        return False


# Detect whether we should output color codes
def _should_color() -> bool:
    """Determine if color output is appropriate for the current terminal.

    Returns:
        True if the terminal supports color output.
    """
    # Force disable via NO_COLOR environment variable (https://no-color.org/)
    if os.environ.get("NO_COLOR"):
        return False

    # Force enable via CLICOLOR_FORCE
    if os.environ.get("CLICOLOR_FORCE"):
        return True

    # Check if output is a TTY
    if hasattr(sys.stdout, "isatty") and sys.stdout.isatty():
        return True

    return False


# Initialize ANSI support on Windows
_IS_COLOR_ENABLED = _should_color() and _enable_windows_ansi()


class Style:
    """ANSI text style constants."""

    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    ITALIC = "\033[3m"
    UNDERLINE = "\033[4m"
    BLINK = "\033[5m"
    REVERSE = "\033[7m"
    HIDDEN = "\033[8m"


class Colors:
    """ANSI color constants with conditional output support.

    When color is disabled (non-TTY or NO_COLOR), all color codes resolve
    to empty strings so output remains clean.
    """

    # Reset
    RESET = Style.RESET if _IS_COLOR_ENABLED else ""

    # Styles
    BOLD = Style.BOLD if _IS_COLOR_ENABLED else ""
    DIM = Style.DIM if _IS_COLOR_ENABLED else ""
    ITALIC = Style.ITALIC if _IS_COLOR_ENABLED else ""
    UNDERLINE = Style.UNDERLINE if _IS_COLOR_ENABLED else ""

    # Foreground colors
    BLACK = "\033[30m" if _IS_COLOR_ENABLED else ""
    RED = "\033[31m" if _IS_COLOR_ENABLED else ""
    GREEN = "\033[32m" if _IS_COLOR_ENABLED else ""
    YELLOW = "\033[33m" if _IS_COLOR_ENABLED else ""
    BLUE = "\033[34m" if _IS_COLOR_ENABLED else ""
    MAGENTA = "\033[35m" if _IS_COLOR_ENABLED else ""
    CYAN = "\033[36m" if _IS_COLOR_ENABLED else ""
    WHITE = "\033[37m" if _IS_COLOR_ENABLED else ""
    GRAY = "\033[90m" if _IS_COLOR_ENABLED else ""

    # Bright foreground colors
    BRIGHT_RED = "\033[91m" if _IS_COLOR_ENABLED else ""
    BRIGHT_GREEN = "\033[92m" if _IS_COLOR_ENABLED else ""
    BRIGHT_YELLOW = "\033[93m" if _IS_COLOR_ENABLED else ""
    BRIGHT_BLUE = "\033[94m" if _IS_COLOR_ENABLED else ""
    BRIGHT_MAGENTA = "\033[95m" if _IS_COLOR_ENABLED else ""
    BRIGHT_CYAN = "\033[96m" if _IS_COLOR_ENABLED else ""
    BRIGHT_WHITE = "\033[97m" if _IS_COLOR_ENABLED else ""

    # Background colors
    BG_BLACK = "\033[40m" if _IS_COLOR_ENABLED else ""
    BG_RED = "\033[41m" if _IS_COLOR_ENABLED else ""
    BG_GREEN = "\033[42m" if _IS_COLOR_ENABLED else ""
    BG_YELLOW = "\033[43m" if _IS_COLOR_ENABLED else ""
    BG_BLUE = "\033[44m" if _IS_COLOR_ENABLED else ""
    BG_MAGENTA = "\033[45m" if _IS_COLOR_ENABLED else ""
    BG_CYAN = "\033[46m" if _IS_COLOR_ENABLED else ""
    BG_WHITE = "\033[47m" if _IS_COLOR_ENABLED else ""

    @classmethod
    def colorize(cls, text: str, color: str, style: str = "") -> str:
        """Wrap text with the given color and optional style codes.

        Args:
            text: The text to colorize.
            color: A color code string (e.g., Colors.RED).
            style: An optional style code string (e.g., Style.BOLD).

        Returns:
            The colorized text string.
        """
        return f"{style}{color}{text}{cls.RESET}"

    @classmethod
    def red(cls, text: str) -> str:
        """Return text in red."""
        return cls.colorize(text, cls.RED)

    @classmethod
    def green(cls, text: str) -> str:
        """Return text in green."""
        return cls.colorize(text, cls.GREEN)

    @classmethod
    def yellow(cls, text: str) -> str:
        """Return text in yellow."""
        return cls.colorize(text, cls.YELLOW)

    @classmethod
    def blue(cls, text: str) -> str:
        """Return text in blue."""
        return cls.colorize(text, cls.BLUE)

    @classmethod
    def cyan(cls, text: str) -> str:
        """Return text in cyan."""
        return cls.colorize(text, cls.CYAN)

    @classmethod
    def magenta(cls, text: str) -> str:
        """Return text in magenta."""
        return cls.colorize(text, cls.MAGENTA)

    @classmethod
    def bold(cls, text: str) -> str:
        """Return text in bold."""
        return cls.colorize(text, "", cls.BOLD)

    @classmethod
    def dim(cls, text: str) -> str:
        """Return text dimmed."""
        return cls.colorize(text, "", cls.DIM)

    @classmethod
    def enabled(cls) -> bool:
        """Check if color output is currently enabled.

        Returns:
            True if colors are active.
        """
        return _IS_COLOR_ENABLED
