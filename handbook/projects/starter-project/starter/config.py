"""Reads config.toml and checks every setting before any work starts."""
import os
import tomllib
from dataclasses import dataclass, field, fields
from pathlib import Path

from starter.errors import ConfigError


@dataclass(frozen=True)               # frozen: nobody can change settings by accident
class AppSettings:
    log_level: str = "INFO"
    log_format: str = "text"
    log_file: Path = Path("logs/starter.log")
    output_dir: Path = Path("output")

    def check(self) -> None:
        if self.log_level not in ("DEBUG", "INFO", "WARNING", "ERROR"):
            raise ConfigError(f"log_level must be DEBUG, INFO, WARNING or ERROR, not {self.log_level!r}")
        if self.log_format not in ("text", "json"):
            raise ConfigError(f"log_format must be text or json, not {self.log_format!r}")


@dataclass(frozen=True)
class CleanCsvSettings:
    input: Path = Path("sample_data/signups.csv")

    def check(self) -> None:
        pass


@dataclass(frozen=True)
class FetchApiSettings:
    url: str = "https://jsonplaceholder.typicode.com/posts"
    first_id: int = 1
    last_id: int = 10
    workers: int = 4
    timeout_seconds: int = 10
    token: str = field(default="", repr=False)    # repr=False keeps it out of logs

    def check(self) -> None:
        if not self.url.startswith(("https://", "http://")):
            raise ConfigError("fetch_api.url must start with https:// or http://")
        if not 1 <= self.first_id <= self.last_id:
            raise ConfigError("fetch_api needs 1 <= first_id <= last_id")
        _at_least_one(self, "workers", "timeout_seconds")


@dataclass(frozen=True)
class CountWordsSettings:
    inbox: Path = Path("sample_data/inbox")
    workers: int = 3

    def check(self) -> None:
        _at_least_one(self, "workers")


@dataclass(frozen=True)
class Config:
    app: AppSettings
    clean_csv: CleanCsvSettings
    fetch_api: FetchApiSettings
    count_words: CountWordsSettings


def load_config(path: Path) -> Config:
    try:
        raw = tomllib.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ConfigError(f"Settings file not found: {path}. Run this from the project folder, or use --config.") from None
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as error:
        raise ConfigError(f"{path} isn't valid TOML: {error}") from error

    sections = {f.name: f.type for f in fields(Config)}
    unknown = set(raw) - set(sections)
    if unknown:
        raise ConfigError(f"Unknown section in {path.name}: {', '.join(sorted(unknown))}")

    # Environment variables win over the file. Useful on servers, and for secrets.
    overrides = {
        ("app", "log_level"): os.environ.get("STARTER_LOG_LEVEL"),
        ("fetch_api", "token"): os.environ.get("STARTER_API_TOKEN"),
    }
    if "token" in raw.get("fetch_api", {}):
        raise ConfigError("Don't put the token in the file. Set STARTER_API_TOKEN instead.")
    for (section, key), value in overrides.items():
        if value:
            raw.setdefault(section, {})[key] = value

    folder = path.resolve().parent
    return Config(**{name: _build(kind, name, raw.get(name, {}), folder) for name, kind in sections.items()})


def _build(kind, section: str, values: dict, folder: Path):
    """Turn one [section] into its dataclass, checking names and types."""
    known = {f.name: f for f in fields(kind)}
    unknown = set(values) - set(known)
    if unknown:
        raise ConfigError(f"Unknown setting in [{section}]: {', '.join(sorted(unknown))}")

    ready = {}
    for name, setting in known.items():
        value = values.get(name, setting.default)
        wanted = (str, Path) if setting.type in (str, Path) else setting.type
        if not isinstance(value, wanted) or isinstance(value, bool) and setting.type is not bool:
            raise ConfigError(f"[{section}] {name} must be {setting.type.__name__}, not {value!r}")
        ready[name] = folder / value if setting.type is Path else value

    settings = kind(**ready)
    settings.check()
    return settings


def _at_least_one(settings, *names: str) -> None:
    for name in names:
        if getattr(settings, name) < 1:
            raise ConfigError(f"{name} must be 1 or more")
