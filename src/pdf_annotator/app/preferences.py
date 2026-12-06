"""Application preferences in a per-user INI file."""

import os
from pathlib import Path

from PySide6.QtCore import QSettings

from .localization import AUTO, LANGUAGES


LANGUAGE_KEY = "ui/language"


def settings_path() -> Path:
    local = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local")
    return local / "pdpdf" / "settings.ini"


class AppPreferences:
    def __init__(self, path: Path | None = None) -> None:
        self.path = path if path is not None else settings_path()
        self.language = self._read_language() or AUTO

    def _open(self) -> QSettings:
        return QSettings(str(self.path), QSettings.Format.IniFormat)

    def _read_language(self) -> str | None:
        settings = self._open()
        settings.sync()
        value = settings.value(LANGUAGE_KEY)
        if settings.status() == QSettings.Status.NoError and isinstance(value, str):
            if value == AUTO or value in LANGUAGES:
                return value
        return None

    def save_language(self, value: str) -> bool:
        if value != AUTO and value not in LANGUAGES:
            raise ValueError(f"Unknown UI language preference: {value}")
        settings = self._open()
        settings.setValue(LANGUAGE_KEY, value)
        settings.sync()
        status = settings.status()
        del settings
        # Qt can repair a malformed INI on sync but retain its earlier FormatError.
        if status == QSettings.Status.AccessError or self._read_language() != value:
            return False
        self.language = value
        return True
