
import configparser
from pathlib import Path


class DBPropertyUtil:

    CONFIG_FILE = Path(__file__).resolve().parent.parent / "config.ini"

    @staticmethod
    def load_properties():
        config = configparser.ConfigParser()

        if not DBPropertyUtil.CONFIG_FILE.exists():
            raise FileNotFoundError(
                f"Configuration file not found: "
                f"{DBPropertyUtil.CONFIG_FILE}"
            )

        config.read(DBPropertyUtil.CONFIG_FILE)

        return config

    @staticmethod
    def get_property(section, key):
        config = DBPropertyUtil.load_properties()

        if not config.has_section(section):
            raise KeyError(f"Section '{section}' not found in config.ini")

        if not config.has_option(section, key):
            raise KeyError(
                f"Property '{key}' not found in section '{section}'"
            )

        return config.get(section, key)
