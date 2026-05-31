"""Configuration management for ParsePilot-CLI."""

import json
import os
from typing import Any, Dict, List, Optional


# Default configuration values
DEFAULT_CONFIG: Dict[str, Any] = {
    "output_format": "text",
    "encoding": "auto",
    "recursive": False,
    "max_depth": 10,
    "exclude_dirs": [".git", ".svn", "__pycache__", "node_modules", ".venv", "venv"],
    "exclude_extensions": [".pyc", ".pyo", ".exe", ".dll", ".so", ".dylib"],
    "batch_limit": 1000,
    "search_max_results": 100,
    "tui_refresh_rate": 1.0,
    "color_output": "auto",
    "log_level": "INFO",
}


class Config:
    """Manages application configuration with file-based persistence.

    Supports loading from JSON config files and environment variable overrides.
    Configuration file locations (in order of priority):
        1. PP_CONFIG environment variable path
        2. .parsepilot.json in current directory
        3. ~/.parsepilot/config.json
    """

    def __init__(self, config_path: Optional[str] = None) -> None:
        """Initialize configuration with optional custom path.

        Args:
            config_path: Explicit path to a JSON configuration file.
        """
        self._data: Dict[str, Any] = dict(DEFAULT_CONFIG)
        self._load(config_path)

    def _load(self, config_path: Optional[str] = None) -> None:
        """Load configuration from file if available.

        Args:
            config_path: Explicit path to a JSON configuration file.
        """
        search_paths: List[str] = []

        if config_path:
            search_paths.append(config_path)

        env_path = os.environ.get("PP_CONFIG", "")
        if env_path:
            search_paths.append(env_path)

        search_paths.append(os.path.join(os.getcwd(), ".parsepilot.json"))
        home_config = os.path.join(os.path.expanduser("~"), ".parsepilot", "config.json")
        search_paths.append(home_config)

        for path in search_paths:
            if os.path.isfile(path):
                try:
                    with open(path, "r", encoding="utf-8") as fh:
                        file_data: Dict[str, Any] = json.load(fh)
                    self._data.update(file_data)
                    return
                except (OSError, json.JSONDecodeError):
                    continue

    def get(self, key: str, default: Any = None) -> Any:
        """Get a configuration value by key.

        Args:
            key: Configuration key name.
            default: Default value if key is not found.

        Returns:
            The configuration value or default.
        """
        return self._data.get(key, default)

    def set(self, key: str, value: Any) -> None:
        """Set a configuration value.

        Args:
            key: Configuration key name.
            value: Value to set.
        """
        self._data[key] = value

    def update(self, overrides: Dict[str, Any]) -> None:
        """Update multiple configuration values at once.

        Args:
            overrides: Dictionary of key-value pairs to update.
        """
        self._data.update(overrides)

    def save(self, path: Optional[str] = None) -> None:
        """Save current configuration to a JSON file.

        Args:
            path: Target file path. Defaults to ~/.parsepilot/config.json.
        """
        if path is None:
            config_dir = os.path.join(os.path.expanduser("~"), ".parsepilot")
            os.makedirs(config_dir, exist_ok=True)
            path = os.path.join(config_dir, "config.json")

        try:
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(self._data, fh, indent=2, ensure_ascii=False)
        except OSError as exc:
            raise RuntimeError(f"Failed to save config to {path}: {exc}") from exc

    def to_dict(self) -> Dict[str, Any]:
        """Return configuration as a plain dictionary.

        Returns:
            Copy of the configuration dictionary.
        """
        return dict(self._data)

    def __repr__(self) -> str:
        """Return string representation of configuration."""
        return f"Config({self._data!r})"
