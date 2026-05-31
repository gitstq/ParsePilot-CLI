# Contributing to ParsePilot-CLI

Thank you for your interest in contributing to ParsePilot-CLI!

## Development Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/your-org/parsepilot-cli.git
   cd parsepilot-cli
   ```

2. Install in development mode:
   ```bash
   pip install -e .
   ```

3. Run tests:
   ```bash
   python -m pytest tests/
   ```

## Project Structure

- `parsepilot_cli/core/` - Core parsing engine (detector, encoder, parsers)
- `parsepilot_cli/tui/` - Terminal UI dashboard
- `parsepilot_cli/utils/` - Utility modules (colors, formatting)

## Adding a New Parser

1. Create a new file in `parsepilot_cli/core/parsers/` (e.g., `myformat_parser.py`)
2. Implement the parser class inheriting from `BaseParser`
3. Use the `@register_parser` decorator to register your format
4. Add tests in `tests/`

Example:

```python
from parsepilot_cli.core.parser import BaseParser, register_parser

@register_parser("myformat", [".myf", ".myfmt"])
class MyFormatParser(BaseParser):
    def parse(self, content: str) -> dict:
        # Parse logic here
        return {"data": parsed_data}
```

## Code Style

- Follow PEP 8
- Use type annotations
- Write docstrings in English
- Keep zero external dependencies

## Pull Request Process

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## Reporting Issues

Please use the GitHub issue tracker to report bugs or request features.
