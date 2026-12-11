"""Resolve the UI font independently of the PDF editor's font families."""

from PySide6.QtGui import QFont


DISPLAY_FAMILY = "Courier Prime"
INTERFACE_FAMILY = "Source Sans 3"
INTERFACE_SIZE = 14
STATUS_SIZE = 13
WELCOME_TITLE_SIZE = 26


def interface_font() -> QFont:
    font = QFont(INTERFACE_FAMILY)
    font.setPixelSize(INTERFACE_SIZE)
    return font


def display_font(size: int = INTERFACE_SIZE) -> QFont:
    font = QFont(DISPLAY_FAMILY)
    font.setPixelSize(size)
    font.setWeight(QFont.Weight.Bold)
    return font


def status_font(base: QFont) -> QFont:
    font = QFont(base)
    font.setPixelSize(STATUS_SIZE)
    return font
