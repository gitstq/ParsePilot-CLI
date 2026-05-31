"""Individual format parser modules.

Each parser is self-contained and registered via the @register_parser decorator.
"""

from parsepilot_cli.core.parsers.json_parser import JsonParser
from parsepilot_cli.core.parsers.yaml_parser import YamlParser
from parsepilot_cli.core.parsers.toml_parser import TomlParser
from parsepilot_cli.core.parsers.xml_parser import XmlParser
from parsepilot_cli.core.parsers.csv_parser import CsvParser
from parsepilot_cli.core.parsers.ini_parser import IniParser
from parsepilot_cli.core.parsers.html_parser import HtmlParser
from parsepilot_cli.core.parsers.markdown_parser import MarkdownParser
from parsepilot_cli.core.parsers.text_parser import TextParser
from parsepilot_cli.core.parsers.log_parser import LogParser
from parsepilot_cli.core.parsers.env_parser import EnvParser
from parsepilot_cli.core.parsers.kv_parser import KvParser
from parsepilot_cli.core.parsers.properties_parser import PropertiesParser

__all__ = [
    "JsonParser",
    "YamlParser",
    "TomlParser",
    "XmlParser",
    "CsvParser",
    "IniParser",
    "HtmlParser",
    "MarkdownParser",
    "TextParser",
    "LogParser",
    "EnvParser",
    "KvParser",
    "PropertiesParser",
]
