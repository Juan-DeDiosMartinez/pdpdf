"""Shared presentation for pdpdf's operational dialogs with native window frames."""

import ctypes
from ctypes import wintypes
import logging
import sys

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QShowEvent
from PySide6.QtWidgets import (QApplication, QCheckBox, QComboBox, QDialog, QLabel, QLineEdit,
                               QListWidget, QPlainTextEdit, QProgressBar, QRadioButton, QSpinBox, QWidget)

from .theme import COLORS, apply_palette, operational_dialog_stylesheet


class OperationalDialog(QDialog):
    def __init__(self, parent: QWidget | None = None, flags: Qt.WindowType = Qt.WindowType.Widget) -> None:
        super().__init__(parent, flags)
        self.setProperty("operationalDialog", True)
        apply_palette(self, dark_dialog=True)

    def apply_operational_style(self) -> None:
        for widget_type in (QLabel, QCheckBox, QRadioButton, QLineEdit, QPlainTextEdit, QSpinBox, QProgressBar):
            for widget in self.findChildren(widget_type):
                widget.setProperty("operationalControl", True)
        for combo in self.findChildren(QComboBox):
            combo.setProperty("operationalField", True)
        listings = self.findChildren(QListWidget)
        for listing in listings:
            listing.setProperty("operationalList", True)
        for area in [*listings, *self.findChildren(QPlainTextEdit)]:
            for bar in (area.verticalScrollBar(), area.horizontalScrollBar()):
                bar.setProperty("documentScrollBar", True)
        # Leave native file dialogs and message boxes to the ordinary Qt/OS path.
        self.setStyleSheet(operational_dialog_stylesheet())

    def showEvent(self, event: QShowEvent) -> None:
        super().showEvent(event)
        if (sys.platform != "win32" or sys.getwindowsversion().build < 22000
                or QApplication.platformName() != "windows"):
            return
        set_attribute = ctypes.windll.dwmapi.DwmSetWindowAttribute
        set_attribute.argtypes = [wintypes.HWND, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD]
        set_attribute.restype = ctypes.c_long
        for attribute, value in ((20, wintypes.BOOL(True)),  # DWMWA_USE_IMMERSIVE_DARK_MODE
                                 (35, _colorref(COLORS.caption)),  # DWMWA_CAPTION_COLOR
                                 (36, _colorref(COLORS.app))):  # DWMWA_TEXT_COLOR
            result = set_attribute(int(self.winId()), attribute, ctypes.byref(value), ctypes.sizeof(value))
            if result:
                logging.getLogger(__name__).debug("DWM caption attribute %s unavailable: %#x",
                                                  attribute, result & 0xFFFFFFFF)


def _colorref(value: str) -> wintypes.DWORD:
    color = QColor(value)
    return wintypes.DWORD(color.red() | (color.green() << 8) | (color.blue() << 16))
