"""CLI command-line interface for ParsePilot-CLI.

Provides the main entry point with argparse-based command parsing
supporting multiple subcommands for file parsing, detection, batch
processing, statistics, search, and TUI dashboard.
"""

import argparse
import json
import os
import sys
import time
from typing import Any, Dict, List, Optional

from parsepilot_cli import __version__
from parsepilot_cli.config import Config
from parsepilot_cli.core.converter import OutputConverter
from parsepilot_cli.core.detector import FileDetector
from parsepilot_cli.core.encoder import EncodingDetector
from parsepilot_cli.core.parser import ParseEngine
from parsepilot_cli.core.stats import StatsEngine
from parsepilot_cli.tui.dashboard import Dashboard
from parsepilot_cli.utils.colors import Colors
from parsepilot_cli.utils.formatting import format_size, format_duration


def create_parser() -> argparse.ArgumentParser:
    """Create and configure the argument parser with all subcommands.

    Returns:
        Configured ArgumentParser instance.
    """
    parser = argparse.ArgumentParser(
        prog="parsepilot",
        description="ParsePilot-CLI: Lightweight Terminal File Intelligent Parsing Engine",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  parsepilot parse config.json              Parse a JSON file\n"
            "  parsepilot parse data.yaml -f table       Parse YAML as table\n"
            "  parsepilot detect unknown_file            Detect file format\n"
            "  parsepilot batch ./config/ -r             Batch parse directory\n"
            "  parsepilot stats ./src/                   Show file statistics\n"
            '  parsepilot search "ERROR" ./app.log       Search in log files\n'
            "  parsepilot serve ./config/               Open TUI dashboard\n"
        ),
    )

    parser.add_argument(
        "-V", "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )

    subparsers = parser.add_subparsers(
        dest="command",
        help="Available commands",
    )

    # ---- parse subcommand ----
    parse_parser = subparsers.add_parser(
        "parse",
        help="Parse a file and display structured output",
        description="Parse a file and display structured output in various formats.",
    )
    parse_parser.add_argument(
        "file",
        help="Path to the file to parse",
    )
    parse_parser.add_argument(
        "-f", "--format",
        choices=["json", "yaml", "table", "tree", "text"],
        default=None,
        help="Output format (default: text)",
    )
    parse_parser.add_argument(
        "-e", "--encoding",
        default="auto",
        help="Character encoding (default: auto-detect)",
    )
    parse_parser.add_argument(
        "-t", "--type",
        default=None,
        dest="type_hint",
        help="Force file format type (e.g., json, yaml, xml)",
    )
    parse_parser.add_argument(
        "-c", "--compact",
        action="store_true",
        help="Compact output (omit metadata)",
    )
    parse_parser.add_argument(
        "--no-color",
        action="store_true",
        help="Disable colored output",
    )

    # ---- detect subcommand ----
    detect_parser = subparsers.add_parser(
        "detect",
        help="Detect file format and encoding",
        description="Detect file format and character encoding.",
    )
    detect_parser.add_argument(
        "file",
        help="Path to the file to detect",
    )
    detect_parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Show detailed detection information",
    )

    # ---- batch subcommand ----
    batch_parser = subparsers.add_parser(
        "batch",
        help="Batch parse multiple files or directories",
        description="Batch parse multiple files or scan directories recursively.",
    )
    batch_parser.add_argument(
        "paths",
        nargs="+",
        help="File paths or directories to parse",
    )
    batch_parser.add_argument(
        "-r", "--recursive",
        action="store_true",
        help="Recursively scan directories",
    )
    batch_parser.add_argument(
        "-d", "--depth",
        type=int,
        default=10,
        help="Maximum recursion depth (default: 10)",
    )
    batch_parser.add_argument(
        "-f", "--format",
        choices=["json", "yaml", "table", "tree", "text"],
        default="table",
        help="Output format (default: table)",
    )
    batch_parser.add_argument(
        "-e", "--encoding",
        default="auto",
        help="Character encoding (default: auto-detect)",
    )
    batch_parser.add_argument(
        "--exclude",
        nargs="+",
        default=[],
        help="Exclude directories matching these names",
    )
    batch_parser.add_argument(
        "--ext",
        nargs="+",
        default=None,
        help="Only process files with these extensions",
    )
    batch_parser.add_argument(
        "--limit",
        type=int,
        default=1000,
        help="Maximum number of files to process (default: 1000)",
    )

    # ---- stats subcommand ----
    stats_parser = subparsers.add_parser(
        "stats",
        help="Show file and content statistics",
        description="Show detailed statistics for files and directories.",
    )
    stats_parser.add_argument(
        "paths",
        nargs="+",
        help="File paths or directories to analyze",
    )
    stats_parser.add_argument(
        "-r", "--recursive",
        action="store_true",
        help="Recursively scan directories",
    )
    stats_parser.add_argument(
        "-f", "--format",
        choices=["json", "yaml", "table", "text"],
        default="text",
        help="Output format (default: text)",
    )
    stats_parser.add_argument(
        "--top-words",
        type=int,
        default=10,
        help="Number of top words to show (default: 10)",
    )

    # ---- search subcommand ----
    search_parser = subparsers.add_parser(
        "search",
        help="Search for patterns in files",
        description="Search for text patterns in files with filtering support.",
    )
    search_parser.add_argument(
        "pattern",
        help="Search pattern (text or regex with --regex)",
    )
    search_parser.add_argument(
        "paths",
        nargs="+",
        help="File paths or directories to search",
    )
    search_parser.add_argument(
        "-r", "--recursive",
        action="store_true",
        help="Recursively scan directories",
    )
    search_parser.add_argument(
        "--regex",
        action="store_true",
        help="Treat pattern as regular expression",
    )
    search_parser.add_argument(
        "-i", "--ignore-case",
        action="store_true",
        default=True,
        help="Case-insensitive search (default: true)",
    )
    search_parser.add_argument(
        "--case-sensitive",
        action="store_true",
        help="Case-sensitive search",
    )
    search_parser.add_argument(
        "-m", "--max-results",
        type=int,
        default=50,
        help="Maximum results per file (default: 50)",
    )
    search_parser.add_argument(
        "--ext",
        nargs="+",
        default=None,
        help="Only search files with these extensions",
    )

    # ---- serve subcommand (TUI dashboard) ----
    serve_parser = subparsers.add_parser(
        "serve",
        help="Open TUI dashboard for interactive browsing",
        description="Open an interactive terminal dashboard for browsing parsed files.",
    )
    serve_parser.add_argument(
        "paths",
        nargs="+",
        help="File paths or directories to browse",
    )
    serve_parser.add_argument(
        "-r", "--recursive",
        action="store_true",
        help="Recursively scan directories",
    )

    # ---- list subcommand ----
    list_parser = subparsers.add_parser(
        "list",
        help="List supported file formats",
        description="List all supported file formats and their extensions.",
    )
    list_parser.add_argument(
        "-f", "--format",
        choices=["json", "yaml", "table", "text"],
        default="table",
        help="Output format (default: table)",
    )

    return parser


def _collect_files(
    paths: List[str],
    recursive: bool = False,
    max_depth: int = 10,
    exclude_dirs: Optional[List[str]] = None,
    extensions: Optional[List[str]] = None,
    limit: int = 1000,
) -> List[str]:
    """Collect file paths from given paths, optionally scanning directories.

    Args:
        paths: List of file or directory paths.
        recursive: Whether to scan directories recursively.
        max_depth: Maximum directory recursion depth.
        exclude_dirs: Directory names to exclude.
        extensions: Only include files with these extensions.
        limit: Maximum number of files to collect.

    Returns:
        List of file paths.
    """
    files: List[str] = []
    exclude = set(exclude_dirs or [])

    for path in paths:
        if os.path.isfile(path):
            if extensions:
                ext = os.path.splitext(path)[1].lower()
                if ext in extensions or ext + "." in extensions:
                    files.append(path)
            else:
                files.append(path)
        elif os.path.isdir(path):
            if recursive:
                collected = _scan_directory(
                    path, max_depth=max_depth,
                    exclude_dirs=exclude, extensions=extensions,
                    limit=limit - len(files),
                )
                files.extend(collected)
            else:
                for entry in os.listdir(path):
                    full = os.path.join(path, entry)
                    if os.path.isfile(full):
                        if extensions:
                            ext = os.path.splitext(full)[1].lower()
                            if ext in extensions or ext + "." in extensions:
                                files.append(full)
                        else:
                            files.append(full)
                        if len(files) >= limit:
                            break

    return files[:limit]


def _scan_directory(
    directory: str,
    max_depth: int = 10,
    current_depth: int = 0,
    exclude_dirs: Optional[set] = None,
    extensions: Optional[List[str]] = None,
    limit: int = 1000,
) -> List[str]:
    """Recursively scan a directory for files.

    Args:
        directory: Root directory path.
        max_depth: Maximum recursion depth.
        current_depth: Current recursion depth.
        exclude_dirs: Directory names to skip.
        extensions: File extensions to include.
        limit: Maximum files to return.

    Returns:
        List of file paths.
    """
    files: List[str] = []
    exclude = exclude_dirs or set()

    if current_depth >= max_depth or len(files) >= limit:
        return files

    try:
        entries = os.listdir(directory)
    except PermissionError:
        return files

    for entry in sorted(entries):
        if len(files) >= limit:
            break

        if entry in exclude:
            continue

        full_path = os.path.join(directory, entry)

        if os.path.isfile(full_path):
            if extensions:
                ext = os.path.splitext(full_path)[1].lower()
                if ext in extensions or ext + "." in extensions:
                    files.append(full_path)
            else:
                files.append(full_path)
        elif os.path.isdir(full_path):
            sub_files = _scan_directory(
                full_path,
                max_depth=max_depth,
                current_depth=current_depth + 1,
                exclude_dirs=exclude,
                extensions=extensions,
                limit=limit - len(files),
            )
            files.extend(sub_files)

    return files


def cmd_parse(args: argparse.Namespace) -> int:
    """Execute the parse subcommand.

    Args:
        args: Parsed command-line arguments.

    Returns:
        Exit code (0 for success, 1 for error).
    """
    filepath = args.file

    if not os.path.isfile(filepath):
        print(f"{Colors.RED}Error: File not found: {filepath}{Colors.RESET}", file=sys.stderr)
        return 1

    engine = ParseEngine()
    result = engine.parse_file(
        filepath,
        encoding=args.encoding,
        format_hint=args.type_hint,
    )

    output_format = args.format or "text"
    converter = OutputConverter(color=not args.no_color)
    output = converter.convert(result, output_format, compact=args.compact)

    print(output)

    return 0 if result.success else 1


def cmd_detect(args: argparse.Namespace) -> int:
    """Execute the detect subcommand.

    Args:
        args: Parsed command-line arguments.

    Returns:
        Exit code (0 for success, 1 for error).
    """
    filepath = args.file

    if not os.path.isfile(filepath):
        print(f"{Colors.RED}Error: File not found: {filepath}{Colors.RESET}", file=sys.stderr)
        return 1

    detector = FileDetector()
    enc_detector = EncodingDetector()

    # Detect format
    fmt = detector.detect(filepath)

    # Detect encoding
    try:
        with open(filepath, "rb") as fh:
            raw = fh.read(512)
        encoding = enc_detector.detect(raw)
    except OSError:
        encoding = "unknown"

    # Get file size
    size = os.path.getsize(filepath)

    if args.verbose:
        # Show detailed info
        print(f"{Colors.BOLD}File:{Colors.RESET} {filepath}")
        print(f"{Colors.BOLD}Format:{Colors.RESET} {fmt}")
        print(f"{Colors.BOLD}Encoding:{Colors.RESET} {encoding}")
        print(f"{Colors.BOLD}Size:{Colors.RESET} {format_size(size)}")
        print(f"{Colors.BOLD}Extension:{Colors.RESET} {os.path.splitext(filepath)[1]}")

        # Show supported extensions for detected format
        ext_map = detector.list_extensions()
        if fmt in ext_map:
            exts = ", ".join(ext_map[fmt])
            print(f"{Colors.BOLD}Extensions:{Colors.RESET} {exts}")

        # Show magic bytes (first 32 bytes)
        try:
            with open(filepath, "rb") as fh:
                header = fh.read(32)
            hex_str = " ".join(f"{b:02x}" for b in header[:16])
            ascii_str = "".join(chr(b) if 32 <= b < 127 else "." for b in header[:16])
            print(f"{Colors.BOLD}Magic Bytes:{Colors.RESET} {hex_str}")
            print(f"{Colors.BOLD}ASCII:{Colors.RESET} {ascii_str}")
        except OSError:
            pass
    else:
        print(f"{fmt}\t{encoding}\t{format_size(size)}\t{filepath}")

    return 0


def cmd_batch(args: argparse.Namespace) -> int:
    """Execute the batch subcommand.

    Args:
        args: Parsed command-line arguments.

    Returns:
        Exit code (0 for success, 1 for error).
    """
    config = Config()
    exclude_dirs = list(config.get("exclude_dirs", [])) + list(args.exclude)

    files = _collect_files(
        args.paths,
        recursive=args.recursive,
        max_depth=args.depth,
        exclude_dirs=exclude_dirs,
        extensions=args.ext,
        limit=args.limit,
    )

    if not files:
        print(f"{Colors.YELLOW}No files found matching the criteria.{Colors.RESET}")
        return 0

    print(f"{Colors.CYAN}Processing {len(files)} file(s)...{Colors.RESET}", file=sys.stderr)

    engine = ParseEngine()
    converter = OutputConverter()
    results: List[Dict[str, Any]] = []
    errors = 0
    start_time = time.monotonic()

    for filepath in files:
        result = engine.parse_file(filepath, encoding=args.encoding)
        results.append(result.to_dict())
        if not result.success:
            errors += 1

    elapsed = time.monotonic() - start_time

    if args.format == "json":
        output = json.dumps(results, indent=2, ensure_ascii=False)
        print(output)
    elif args.format == "yaml":
        from parsepilot_cli.utils.formatting import format_yaml_like
        print(format_yaml_like(results))
    elif args.format == "table":
        headers = ["#", "Format", "Encoding", "Size", "Status", "File"]
        rows: List[List[str]] = []
        for i, r in enumerate(results, 1):
            status = "OK" if r.get("success", True) else "ERR"
            rows.append([
                str(i),
                r.get("format", "?"),
                r.get("encoding", "?"),
                format_size(r.get("metadata", {}).get("file_size", 0)),
                status,
                r.get("filepath", "?"),
            ])
        from parsepilot_cli.utils.formatting import format_table
        print(format_table(headers, rows, max_col_width=60))
    elif args.format == "tree":
        from parsepilot_cli.utils.formatting import format_tree
        print(format_tree(results))
    else:
        for r in results:
            status = Colors.green("OK") if r.get("success", True) else Colors.red("ERR")
            fmt = r.get("format", "?")
            fp = r.get("filepath", "?")
            sz = format_size(r.get("metadata", {}).get("file_size", 0))
            print(f"  {status} [{fmt:>8}] {sz:>8}  {fp}")

    print(
        f"\n{Colors.CYAN}Done: {len(files)} files, "
        f"{errors} errors, {format_duration(elapsed)}{Colors.RESET}",
        file=sys.stderr,
    )

    return 0 if errors == 0 else 1


def cmd_stats(args: argparse.Namespace) -> int:
    """Execute the stats subcommand.

    Args:
        args: Parsed command-line arguments.

    Returns:
        Exit code (0 for success, 1 for error).
    """
    files = _collect_files(args.paths, recursive=args.recursive)

    if not files:
        print(f"{Colors.YELLOW}No files found.{Colors.RESET}")
        return 0

    stats_engine = StatsEngine()
    batch_stats = stats_engine.analyze_batch(files)

    if args.format == "json":
        print(json.dumps(batch_stats.to_dict(), indent=2, ensure_ascii=False))
    elif args.format == "yaml":
        from parsepilot_cli.utils.formatting import format_yaml_like
        print(format_yaml_like(batch_stats.to_dict()))
    elif args.format == "table":
        from parsepilot_cli.utils.formatting import format_table
        headers = ["Metric", "Value"]
        rows = [
            ["Total Files", str(batch_stats.total_files)],
            ["Total Size", format_size(batch_stats.total_size)],
            ["Total Lines", str(batch_stats.total_lines)],
            ["Processing Time", format_duration(batch_stats.processing_time)],
            ["Errors", str(len(batch_stats.errors))],
        ]
        print(format_table(headers, rows))
        print()

        # Format distribution
        if batch_stats.format_distribution:
            print(f"{Colors.BOLD}Format Distribution:{Colors.RESET}")
            headers = ["Format", "Count", "Percentage"]
            rows = []
            for fmt, count in sorted(batch_stats.format_distribution.items(), key=lambda x: -x[1]):
                pct = count / max(batch_stats.total_files, 1) * 100
                rows.append([fmt, str(count), f"{pct:.1f}%"])
            print(format_table(headers, rows))
    else:
        print(f"{Colors.BOLD}File Statistics{Colors.RESET}")
        print(f"  Total Files:     {batch_stats.total_files}")
        print(f"  Total Size:      {format_size(batch_stats.total_size)}")
        print(f"  Total Lines:     {batch_stats.total_lines}")
        print(f"  Processing Time: {format_duration(batch_stats.processing_time)}")
        print(f"  Errors:          {len(batch_stats.errors)}")

        if batch_stats.format_distribution:
            print(f"\n{Colors.BOLD}Format Distribution:{Colors.RESET}")
            for fmt, count in sorted(batch_stats.format_distribution.items(), key=lambda x: -x[1]):
                pct = count / max(batch_stats.total_files, 1) * 100
                bar_len = int(pct / 2)
                bar = "#" * bar_len
                print(f"  {fmt:>12}: {count:>4} ({pct:5.1f}%) {bar}")

        if batch_stats.encoding_distribution:
            print(f"\n{Colors.BOLD}Encoding Distribution:{Colors.RESET}")
            for enc, count in sorted(batch_stats.encoding_distribution.items(), key=lambda x: -x[1]):
                print(f"  {enc:>16}: {count:>4}")

    return 0


def cmd_search(args: argparse.Namespace) -> int:
    """Execute the search subcommand.

    Args:
        args: Parsed command-line arguments.

    Returns:
        Exit code (0 for success, 1 for error).
    """
    files = _collect_files(
        args.paths,
        recursive=args.recursive,
        extensions=args.ext,
    )

    if not files:
        print(f"{Colors.YELLOW}No files found.{Colors.RESET}")
        return 0

    case_sensitive = args.case_sensitive or not args.ignore_case
    stats_engine = StatsEngine()

    total_matches = 0
    files_with_matches = 0

    for filepath in files:
        try:
            enc_detector = EncodingDetector()
            with open(filepath, "rb") as fh:
                raw = fh.read()
            content, encoding = enc_detector.detect_and_decode(raw)

            results = stats_engine.search_content(
                content,
                args.pattern,
                case_sensitive=case_sensitive,
                regex=args.regex,
                max_results=args.max_results,
            )

            if results:
                files_with_matches += 1
                total_matches += len(results)
                print(f"\n{Colors.BOLD}{Colors.CYAN}{filepath}{Colors.RESET} "
                      f"({len(results)} match(es))")

                for match in results:
                    line_num = match["line_number"]
                    line_content = match["content"].strip()
                    # Highlight matches
                    if Colors.enabled():
                        highlighted = _highlight_match(line_content, args.pattern, case_sensitive, args.regex)
                    else:
                        highlighted = line_content
                    print(f"  {Colors.DIM}{line_num:>5}:{Colors.RESET} {highlighted}")

        except (OSError, ValueError) as exc:
            print(f"{Colors.RED}Error reading {filepath}: {exc}{Colors.RESET}", file=sys.stderr)

    print(
        f"\n{Colors.CYAN}Found {total_matches} match(es) in "
        f"{files_with_matches} file(s) out of {len(files)} searched.{Colors.RESET}",
        file=sys.stderr,
    )

    return 0


def _highlight_match(
    text: str,
    pattern: str,
    case_sensitive: bool = False,
    is_regex: bool = False,
) -> str:
    """Highlight matched portions of text with ANSI colors.

    Args:
        text: The text to highlight.
        pattern: Search pattern.
        case_sensitive: Whether search is case sensitive.
        is_regex: Whether pattern is a regex.

    Returns:
        Text with matches highlighted.
    """
    import re

    flags = 0 if case_sensitive else re.IGNORECASE

    if is_regex:
        try:
            compiled = re.compile(pattern, flags)
        except re.error:
            return text
    else:
        compiled = re.compile(re.escape(pattern), flags)

    parts = []
    last_end = 0
    for match in compiled.finditer(text):
        start, end = match.span()
        parts.append(text[last_end:start])
        parts.append(f"{Colors.RED}{Colors.BOLD}{text[start:end]}{Colors.RESET}")
        last_end = end
    parts.append(text[last_end:])

    return "".join(parts)


def cmd_serve(args: argparse.Namespace) -> int:
    """Execute the serve subcommand (TUI dashboard).

    Args:
        args: Parsed command-line arguments.

    Returns:
        Exit code (0 for success, 1 for error).
    """
    files = _collect_files(args.paths, recursive=args.recursive)

    if not files:
        print(f"{Colors.YELLOW}No files found.{Colors.RESET}")
        return 0

    print(f"{Colors.CYAN}Loading {len(files)} file(s)...{Colors.RESET}", file=sys.stderr)

    engine = ParseEngine()
    results: List[Dict[str, Any]] = []

    for filepath in files:
        result = engine.parse_file(filepath)
        results.append(result.to_dict())

    # Check if we're in an interactive terminal
    if not sys.stdout.isatty():
        # Non-interactive: print static dashboard
        dashboard = Dashboard(results)
        print(dashboard.render_static())
        return 0

    # Interactive: launch TUI
    try:
        dashboard = Dashboard(results)
        dashboard.run()
    except KeyboardInterrupt:
        print(f"\n{Colors.CYAN}Dashboard closed.{Colors.RESET}")

    return 0


def cmd_list(args: argparse.Namespace) -> int:
    """Execute the list subcommand.

    Args:
        args: Parsed command-line arguments.

    Returns:
        Exit code (0 for success).
    """
    detector = FileDetector()
    engine = ParseEngine()
    formats = engine.get_registered_formats()
    ext_map = detector.list_extensions()

    if args.format == "json":
        print(json.dumps(ext_map, indent=2, ensure_ascii=False))
    elif args.format == "yaml":
        from parsepilot_cli.utils.formatting import format_yaml_like
        print(format_yaml_like(ext_map))
    elif args.format == "table":
        from parsepilot_cli.utils.formatting import format_table
        headers = ["Format", "Extensions", "Parser"]
        rows = []
        for fmt in sorted(ext_map.keys()):
            exts = ", ".join(ext_map[fmt])
            has_parser = Colors.green("Yes") if fmt in formats else Colors.red("No")
            rows.append([fmt, exts, has_parser])
        print(format_table(headers, rows, max_col_width=60))
    else:
        print(f"{Colors.BOLD}Supported Formats ({len(ext_map)}):{Colors.RESET}")
        for fmt in sorted(ext_map.keys()):
            exts = ", ".join(ext_map[fmt])
            has_parser = " *" if fmt in formats else ""
            print(f"  {fmt:>12}: {exts}{has_parser}")
        print(f"\n  {Colors.DIM}* = has registered parser{Colors.RESET}")

    return 0


def main(argv: Optional[List[str]] = None) -> int:
    """Main entry point for the ParsePilot CLI.

    Args:
        argv: Command-line arguments (defaults to sys.argv).

    Returns:
        Exit code (0 for success, non-zero for errors).
    """
    parser = create_parser()
    args = parser.parse_args(argv)

    if not args.command:
        parser.print_help()
        return 0

    # Dispatch to subcommand handler
    handlers = {
        "parse": cmd_parse,
        "detect": cmd_detect,
        "batch": cmd_batch,
        "stats": cmd_stats,
        "search": cmd_search,
        "serve": cmd_serve,
        "list": cmd_list,
    }

    handler = handlers.get(args.command)
    if handler:
        try:
            return handler(args)
        except KeyboardInterrupt:
            print(f"\n{Colors.YELLOW}Interrupted.{Colors.RESET}", file=sys.stderr)
            return 130
        except Exception as exc:
            print(f"{Colors.RED}Error: {exc}{Colors.RESET}", file=sys.stderr)
            return 1
    else:
        parser.print_help()
        return 1
