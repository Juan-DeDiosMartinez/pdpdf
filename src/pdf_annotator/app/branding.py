"""Shared source/frozen display identity and package-relative icon."""

from importlib.metadata import version
from pathlib import Path
import sys
import tomllib

from PySide6.QtCore import QCoreApplication
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from .. import APPLICATION_NAME


ICON_PATH = Path(__file__).resolve().parents[1] / "assets/branding/pdpdf.png"
WINDOW_ICON_PATH = ICON_PATH.with_suffix(".ico")
WORDMARK_PATH = ICON_PATH.with_name("pdpdf-wordmark.png")
WORDMARK_DARK_PATH = ICON_PATH.with_name("pdpdf-wordmark-dark.png")
LOGO_PATH = ICON_PATH.with_name("pdpdf-logo.png")
LOGO_DARK_PATH = ICON_PATH.with_name("pdpdf-logo-dark.png")


def application_version() -> str:
    module = Path(__file__).resolve()
    root = module.parents[1] if getattr(sys, "frozen", False) else module.parents[3]
    project = root / "pyproject.toml"
    if project.is_file():
        return tomllib.loads(project.read_text(encoding="utf-8"))["project"]["version"]
    return version("personal-pdf-annotator")


def apply_branding(app: QApplication) -> None:
    app.setApplicationName(APPLICATION_NAME)
    icon = QIcon(str(WINDOW_ICON_PATH))
    if icon.pixmap(32, 32).isNull():
        raise RuntimeError(QCoreApplication.translate("Bootstrap", "The application icon is unavailable."))
    app.setWindowIcon(icon)
