"""Presentation tokens and shared Qt styling for the desktop shell."""

from dataclasses import dataclass
from pathlib import Path

from PySide6.QtCore import QRectF
from PySide6.QtGui import QColor, QPainter, QPalette
from PySide6.QtWidgets import QGraphicsEffect, QWidget


@dataclass(frozen=True, slots=True)
class UiColors:
    app: str = "#FCF8E3"
    chrome: str = "#F5EFD6"
    surface: str = "#FFFCF1"
    canvas: str = "#41413D"
    caption: str = "#30302D"
    white: str = "#FFFFFF"
    accent: str = "#87BED5"
    active: str = "#C4E1EC"
    hover: str = "#E3EFF1"
    pressed: str = "#A5CCD9"
    primary: str = "#151515"
    secondary: str = "#514D42"
    disabled: str = "#767061"
    divider: str = "#9A9381"
    focus: str = "#23566A"
    success: str = "#91CEBB"
    warning: str = "#F18B57"
    warning_text: str = "#8B361E"

    @property
    def border(self) -> str:
        return self.primary


COLORS = UiColors()
BORDER = 2
RADIUS = 6
SHADOW_OFFSET = 3
GAP = 4
STATUS_BUTTON_VERTICAL_BORDER = 1
SCROLLBAR = 12
SCROLL_STEP_BORDER = 1
SCROLL_STEP_SHADOW = 1
SCROLL_ARROW_PATH = Path(__file__).resolve().parents[1] / "assets/scrollbar"


class SurfaceShadow(QGraphicsEffect):
    """Draw a solid offset in the same logical coordinates as the control."""

    def boundingRectFor(self, rect: QRectF) -> QRectF:
        return rect.united(rect.translated(SHADOW_OFFSET, SHADOW_OFFSET))

    def draw(self, painter: QPainter) -> None:
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(QColor(COLORS.border))
        painter.setBrush(QColor(COLORS.border))
        rect = self.sourceBoundingRect().adjusted(.5, .5, -.5, -.5)
        painter.drawRoundedRect(rect.translated(SHADOW_OFFSET, SHADOW_OFFSET), RADIUS, RADIUS)
        painter.restore()
        self.drawSource(painter)


def apply_palette(widget: QWidget, *, dark_dialog: bool = False) -> None:
    palette = widget.palette()
    for role, color in (
        (QPalette.ColorRole.Window, COLORS.canvas if dark_dialog else COLORS.app),
        (QPalette.ColorRole.WindowText, COLORS.app if dark_dialog else COLORS.primary),
        (QPalette.ColorRole.Base, COLORS.surface), (QPalette.ColorRole.AlternateBase, COLORS.chrome),
        (QPalette.ColorRole.Text, COLORS.primary), (QPalette.ColorRole.Button, COLORS.app),
        (QPalette.ColorRole.ButtonText, COLORS.primary), (QPalette.ColorRole.Highlight, COLORS.accent),
        (QPalette.ColorRole.HighlightedText, COLORS.primary), (QPalette.ColorRole.PlaceholderText, COLORS.secondary),
        (QPalette.ColorRole.ToolTipBase, COLORS.app), (QPalette.ColorRole.ToolTipText, COLORS.primary),
    ):
        palette.setColor(role, QColor(color))
    for role in (QPalette.ColorRole.WindowText, QPalette.ColorRole.Text, QPalette.ColorRole.ButtonText):
        palette.setColor(QPalette.ColorGroup.Disabled, role, QColor(COLORS.disabled))
    if dark_dialog:
        palette.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.WindowText, QColor(COLORS.divider))
    widget.setPalette(palette)


def application_stylesheet(*, welcome: bool = False) -> str:
    caption = COLORS.canvas if welcome else COLORS.accent
    caption_text = COLORS.app if welcome else COLORS.primary
    pane_border = "0" if welcome else f"{BORDER}px solid {COLORS.canvas}"
    brand_border = "1px solid transparent" if welcome else f"1px solid {COLORS.focus}"
    arrow_resource = SCROLL_ARROW_PATH.as_posix()
    # QSS adds the border widths to each line subcontrol's content size.
    step_content = SCROLLBAR - 2 * SCROLL_STEP_BORDER - SCROLL_STEP_SHADOW
    caption_states = f"""
    QToolButton#windowCaptionButton:hover {{ background: {COLORS.secondary}; }}
    QToolButton#windowCaptionButton:pressed, QToolButton#windowCloseButton:pressed {{
        background: {COLORS.primary}; }}
    QToolButton#windowCloseButton:hover:!pressed {{ background: {COLORS.warning_text}; }}
    QToolButton#windowCaptionButton:focus, QToolButton#windowCloseButton:focus {{
        border-color: {COLORS.accent}; }}
    """ if welcome else ""
    review_status_colors = "" if welcome else f"""
    QToolButton#reviewStatus {{ color: {COLORS.app}; }}
    QToolButton#reviewStatus:focus {{ border-color: {COLORS.accent}; }}
    QToolButton#reviewStatus:hover, QToolButton#reviewStatus:pressed {{ color: {COLORS.primary}; }}
    QToolButton#reviewStatus:disabled {{ color: {COLORS.divider}; }}
    """
    return f"""
    QMainWindow {{ background: {COLORS.canvas}; }}
    QTabWidget#documentTabs {{ background: {caption}; }}
    QTabWidget#documentTabs::pane {{ border: 0; border-top: {pane_border};
                                     background: {COLORS.canvas}; }}
    QAbstractScrollArea#documentViewport {{ border: 0; }}
    QDialog {{ background: {COLORS.app}; }}
    QMessageBox {{ background: {COLORS.app}; }}
    QMessageBox QLabel {{ color: {COLORS.primary}; }}
    QScrollArea#welcomePanel, QWidget#welcomeSurface {{ background: {COLORS.canvas}; }}
    QLabel#welcomeTitle {{ color: {COLORS.accent}; }}
    QLabel#welcomeHint {{ color: {COLORS.app}; }}
    QStatusBar {{ background: {COLORS.canvas}; border-top: 1px solid transparent;
                  color: {COLORS.app}; padding: 0 {GAP}px; }}
    QStatusBar::item {{ border: 0; }}
    QLabel#pageCount {{ color: {COLORS.app}; }}
    QMenuBar#documentChromeMenu {{ background: transparent; padding: 2px 0; spacing: 2px; }}
    QWidget#chromeBrand {{ background: transparent; border-right: {brand_border}; }}
    QMenuBar#documentChromeMenu::item {{ background: transparent; border: 1px solid transparent;
        color: {caption_text}; border-radius: {RADIUS}px; padding: 8px 8px 0; }}
    QMenuBar#documentChromeMenu::item:selected {{ color: {COLORS.primary};
        background: {COLORS.active}; border-color: {COLORS.focus}; }}
    QMenuBar#documentChromeMenu::item:pressed {{ color: {COLORS.primary}; background: {COLORS.app}; }}
    QMenuBar#documentChromeMenu::item:disabled {{ color: {COLORS.divider if welcome else COLORS.secondary}; }}
    QToolBar {{ background: {COLORS.chrome}; border: 0; spacing: {GAP}px; padding: 4px 6px; }}
    QToolBar::separator {{ background: {COLORS.divider}; width: 1px; margin: {GAP}px; }}
    QTabBar {{ background: transparent; }}
    QTabBar::tab {{ background: {COLORS.active}; color: {COLORS.primary};
        border: 1px solid {COLORS.focus}; border-radius: {RADIUS}px;
        padding: 3px 7px 3px 10px; margin: 1px 2px; }}
    QTabBar::tab:selected {{ background: {COLORS.app}; border: {BORDER}px solid {COLORS.border};
        padding: 2px 6px 2px 9px; }}
    QTabBar::tab:!selected:hover {{ background: {COLORS.hover}; }}
    QTabBar::tab:focus {{ border-color: {COLORS.focus}; border-bottom-color: {COLORS.border}; }}
    QTabBar::close-button {{ subcontrol-position: right; width: 22px; height: 22px; }}
    QToolButton, QPushButton {{ color: {COLORS.primary}; border: {BORDER}px solid transparent;
        border-radius: {RADIUS}px; padding: 3px 6px; }}
    QToolButton#reviewStatus {{
        padding: 0 6px; border-width: {STATUS_BUTTON_VERTICAL_BORDER}px {BORDER}px;
    }}
    QPushButton {{ background: {COLORS.app}; border-color: {COLORS.border}; }}
    QPushButton:default, QPushButton#welcomeOpen {{ background: {COLORS.accent}; }}
    QPushButton#welcomeOpen {{ padding: 6px 14px; }}
    QToolButton:hover, QPushButton:hover {{ background: {COLORS.hover}; }}
    QPushButton:default:hover, QPushButton#welcomeOpen:hover {{ background: {COLORS.active}; }}
    QToolButton:checked, QPushButton:checked {{ background: {COLORS.accent}; border-color: {COLORS.border}; }}
    QToolButton:checked:hover {{ background: {COLORS.active}; }}
    QToolButton:pressed, QPushButton:pressed, QPushButton#welcomeOpen:pressed {{ background: {COLORS.pressed}; }}
    QToolButton:focus, QPushButton:focus, QPushButton:default:focus {{ border-color: {COLORS.focus}; }}
    QToolButton:disabled, QPushButton:disabled {{ color: {COLORS.disabled}; }}
    {review_status_colors}
    QPushButton:disabled, QPushButton#welcomeOpen:disabled {{
        background: {COLORS.chrome}; border-color: {COLORS.divider}; }}
    QToolButton#windowCaptionButton, QToolButton#windowCloseButton {{ padding: 0; margin: 2px 0; }}
    QToolButton#windowCloseButton:hover {{ background: {COLORS.warning}; }}
    QToolButton#windowCloseButton:pressed {{ background: {COLORS.warning}; border-color: {COLORS.border}; }}
    {caption_states}
    QToolButton#paletteToolButton, QToolButton#contextIconButton, QToolButton#formatToggle {{ padding: 0; }}
    QToolButton#formatToggle {{ min-width: 34px; min-height: 34px; max-width: 34px; max-height: 34px;
        font-size: 16px; }}
    QToolButton#colorControl {{ min-width: 30px; min-height: 30px; max-width: 34px; max-height: 34px;
        padding: 0; }}
    QFrame#floatingAnnotationPalette, QFrame#contextualCreationProperties, QFrame#pdfTextSelectionBar {{
        background: {COLORS.app}; border: {BORDER}px solid {COLORS.border}; border-radius: {RADIUS}px; }}
    QFrame#paletteDragHandle {{ background: {COLORS.secondary}; border: 0; border-radius: 1px; }}
    QMenu {{ background: {COLORS.app}; color: {COLORS.primary}; border: {BORDER}px solid {COLORS.border};
        border-radius: {RADIUS}px; padding: {GAP}px; }}
    QMenu::item {{ padding: 5px 24px 5px 12px; border-radius: {RADIUS}px; }}
    QMenu::item:selected {{ background: {COLORS.active}; }}
    QMenu::item:pressed {{ background: {COLORS.pressed}; }}
    QMenu::item:disabled {{ color: {COLORS.disabled}; }}
    QMenu::separator {{ height: 1px; background: {COLORS.divider}; margin: {GAP}px 6px; }}
    QLineEdit, QPlainTextEdit, QSpinBox {{ background: {COLORS.surface}; color: {COLORS.primary};
        selection-background-color: {COLORS.accent}; selection-color: {COLORS.primary};
        border: {BORDER}px solid {COLORS.border}; border-radius: {RADIUS}px; padding: 3px 6px; }}
    QLineEdit:focus, QPlainTextEdit:focus, QSpinBox:focus {{ border-color: {COLORS.focus}; }}
    QLineEdit:disabled, QPlainTextEdit:disabled, QSpinBox:disabled {{
        color: {COLORS.disabled}; background: {COLORS.chrome}; border-color: {COLORS.divider}; }}
    QRadioButton::indicator {{ width: 10px; height: 10px; border: {BORDER}px solid {COLORS.border};
        border-radius: 7px; background: {COLORS.surface}; }}
    QRadioButton::indicator:checked {{ background: {COLORS.focus}; }}
    QRadioButton::indicator:hover, QRadioButton::indicator:focus {{ border-color: {COLORS.focus}; }}
    QRadioButton::indicator:disabled {{ background: {COLORS.chrome}; border-color: {COLORS.divider}; }}
    QRadioButton::indicator:checked:disabled {{ background: {COLORS.disabled}; }}
    QToolButton#contextFontFamily, QToolButton#contextStepButton, QToolButton#viewZoomButton {{
        background: {COLORS.app}; border-color: {COLORS.border}; }}
    QToolButton#contextFontFamily:hover, QToolButton#contextStepButton:hover, QToolButton#viewZoomButton:hover {{
        background: {COLORS.hover}; }}
    QToolButton#contextFontFamily:pressed, QToolButton#contextStepButton:pressed, QToolButton#viewZoomButton:pressed {{
        background: {COLORS.pressed}; }}
    QToolButton#contextFontFamily:focus, QToolButton#contextStepButton:focus, QToolButton#viewZoomButton:focus {{
        border-color: {COLORS.focus}; }}
    QToolButton#contextFontFamily:disabled, QToolButton#contextStepButton:disabled, QToolButton#viewZoomButton:disabled {{
        background: {COLORS.chrome}; border-color: {COLORS.divider}; }}
    CenteredMenuButton::menu-indicator {{ image: none; width: 0; height: 0; }}
    QSpinBox#contextFontSize {{ padding: 3px; }}
    QToolButton#contextStepButton, QToolButton#viewZoomButton {{ padding: 0; }}
    QWidget#viewZoomRow {{ background: transparent; }}
    QLabel#viewZoomLabel {{ min-width: 46px; color: {COLORS.primary}; }}
    QDockWidget, QListWidget {{ background: {COLORS.chrome}; color: {COLORS.primary}; }}
    QDockWidget::title {{ background: {COLORS.chrome}; padding: 6px 9px;
        border-bottom: {BORDER}px solid {COLORS.border}; }}
    QListWidget, QTextEdit#annotation_detail {{ border: 0; }}
    QListWidget#annotation_list, QTextEdit#annotation_detail {{ background: transparent; }}
    QTextEdit#annotation_detail {{ color: {COLORS.primary};
        selection-background-color: {COLORS.accent}; selection-color: {COLORS.primary}; }}
    QLabel#annotation_author {{ color: {COLORS.primary}; }}
    QWidget#annotation_card QPushButton {{ text-align: left; background: transparent; border-color: transparent; }}
    QWidget#annotation_card QPushButton:hover {{ background: {COLORS.hover}; }}
    QWidget#annotation_card QPushButton:focus {{ border-color: {COLORS.focus}; }}
    QListWidget::item {{ padding: 6px 8px; border-radius: {RADIUS}px; }}
    QListWidget#annotation_list::item {{ padding: 0; }}
    QListWidget::item:hover {{ background: {COLORS.hover}; }}
    QListWidget::item:selected {{ background: {COLORS.active}; color: {COLORS.primary}; }}
    QMainWindow::separator {{ background: {COLORS.border}; }}
    QMainWindow::separator:vertical {{ width: 1px; border-left: 3px solid {COLORS.app};
        border-right: 3px solid {COLORS.app}; }}
    QMainWindow::separator:horizontal {{ height: 1px; border-top: 3px solid {COLORS.app};
        border-bottom: 3px solid {COLORS.app}; }}
    QScrollBar {{ background: {COLORS.chrome}; border: 0; }}
    QScrollBar:vertical {{ width: {SCROLLBAR}px; margin: {SCROLLBAR}px 0; }}
    QScrollBar:horizontal {{ height: {SCROLLBAR}px; margin: 0 {SCROLLBAR}px; }}
    QScrollBar::handle {{ background: {COLORS.app}; border: 1px solid {COLORS.secondary};
        border-radius: {RADIUS - 2}px; margin: 1px; }}
    QScrollBar::handle:vertical {{ min-height: 26px; }}
    QScrollBar::handle:horizontal {{ min-width: 26px; }}
    QScrollBar::handle:hover {{ background: {COLORS.active}; }}
    QScrollBar::handle:pressed {{ background: {COLORS.accent}; border-color: {COLORS.border}; }}
    QScrollBar::sub-line:vertical {{ subcontrol-origin: margin; subcontrol-position: top;
        height: {SCROLLBAR}px; }}
    QScrollBar::add-line:vertical {{ subcontrol-origin: margin; subcontrol-position: bottom;
        height: {SCROLLBAR}px; }}
    QScrollBar::sub-line:horizontal {{ subcontrol-origin: margin; subcontrol-position: left;
        width: {SCROLLBAR}px; }}
    QScrollBar::add-line:horizontal {{ subcontrol-origin: margin; subcontrol-position: right;
        width: {SCROLLBAR}px; }}
    QListView#derivationPages QScrollBar:vertical {{ width: {SCROLLBAR - BORDER}px; margin: 0; }}
    QListView#derivationPages QScrollBar::add-line:vertical,
    QListView#derivationPages QScrollBar::sub-line:vertical {{ height: 0; }}
    QScrollBar::add-page, QScrollBar::sub-page {{ background: transparent; }}
    QScrollBar[documentScrollBar="true"] {{ background: {COLORS.canvas}; }}
    QScrollBar[documentScrollBar="true"]::handle {{ border-color: {COLORS.border}; }}
    QScrollBar[documentScrollBar="true"]::sub-line, QScrollBar[documentScrollBar="true"]::add-line {{
        background: {COLORS.app}; border: {SCROLL_STEP_BORDER}px solid {COLORS.border};
        border-right-width: {SCROLL_STEP_BORDER + SCROLL_STEP_SHADOW}px;
        border-bottom-width: {SCROLL_STEP_BORDER + SCROLL_STEP_SHADOW}px;
    }}
    QScrollBar[documentScrollBar="true"]::sub-line:vertical,
    QScrollBar[documentScrollBar="true"]::add-line:vertical {{ height: {step_content}px; }}
    QScrollBar[documentScrollBar="true"]::sub-line:horizontal,
    QScrollBar[documentScrollBar="true"]::add-line:horizontal {{ width: {step_content}px; }}
    QScrollBar[documentScrollBar="true"]::sub-line:hover,
    QScrollBar[documentScrollBar="true"]::add-line:hover {{ background: {COLORS.active}; }}
    QScrollBar[documentScrollBar="true"]::sub-line:pressed,
    QScrollBar[documentScrollBar="true"]::add-line:pressed {{ background: {COLORS.pressed}; }}
    QScrollBar[documentScrollBar="true"]::sub-line:disabled,
    QScrollBar[documentScrollBar="true"]::add-line:disabled {{ border-color: {COLORS.divider}; }}
    QScrollBar[documentScrollBar="true"]::up-arrow,
    QScrollBar[documentScrollBar="true"]::down-arrow,
    QScrollBar[documentScrollBar="true"]::left-arrow,
    QScrollBar[documentScrollBar="true"]::right-arrow {{ width: 7px; height: 7px; }}
    QScrollBar[documentScrollBar="true"]::up-arrow {{ image: url("{arrow_resource}/arrow-up.png"); }}
    QScrollBar[documentScrollBar="true"]::down-arrow {{ image: url("{arrow_resource}/arrow-down.png"); }}
    QScrollBar[documentScrollBar="true"]::left-arrow {{ image: url("{arrow_resource}/arrow-left.png"); }}
    QScrollBar[documentScrollBar="true"]::right-arrow {{ image: url("{arrow_resource}/arrow-right.png"); }}
    """


def operational_dialog_stylesheet() -> str:
    return application_stylesheet() + f"""
    QDialog[operationalDialog="true"] {{ background: {COLORS.canvas}; color: {COLORS.app}; }}
    QLabel[operationalControl="true"], QCheckBox[operationalControl="true"], QRadioButton[operationalControl="true"] {{
        color: {COLORS.app}; }}
    QLabel[operationalControl="true"]:disabled, QCheckBox[operationalControl="true"]:disabled,
    QRadioButton[operationalControl="true"]:disabled {{ color: {COLORS.divider}; }}
    QCheckBox[operationalControl="true"]::indicator, QRadioButton[operationalControl="true"]::indicator {{
        width: 10px; height: 10px; background: {COLORS.canvas}; border: 2px solid {COLORS.app}; }}
    QCheckBox[operationalControl="true"]::indicator {{ border-radius: 2px; }}
    QRadioButton[operationalControl="true"]::indicator {{ border-radius: 7px; }}
    QCheckBox[operationalControl="true"]::indicator:checked,
    QRadioButton[operationalControl="true"]::indicator:checked {{ background: {COLORS.accent}; }}
    QCheckBox[operationalControl="true"]::indicator:hover,
    QRadioButton[operationalControl="true"]::indicator:hover {{
        border-color: {COLORS.accent}; background: {COLORS.focus}; }}
    QCheckBox[operationalControl="true"]::indicator:checked:hover,
    QRadioButton[operationalControl="true"]::indicator:checked:hover {{ background: {COLORS.active}; }}
    QCheckBox[operationalControl="true"]::indicator:pressed,
    QRadioButton[operationalControl="true"]::indicator:pressed {{ background: {COLORS.pressed}; }}
    QCheckBox[operationalControl="true"]::indicator:focus,
    QRadioButton[operationalControl="true"]::indicator:focus {{ border-color: {COLORS.accent}; }}
    QCheckBox[operationalControl="true"]::indicator:disabled,
    QRadioButton[operationalControl="true"]::indicator:disabled {{ border-color: {COLORS.divider}; }}
    QCheckBox[operationalControl="true"]::indicator:checked:disabled,
    QRadioButton[operationalControl="true"]::indicator:checked:disabled {{ background: {COLORS.divider}; }}
    QLineEdit[operationalControl="true"], QPlainTextEdit[operationalControl="true"],
    QSpinBox[operationalControl="true"] {{ background: {COLORS.app}; }}
    QLineEdit[operationalControl="true"]:disabled, QPlainTextEdit[operationalControl="true"]:disabled,
    QSpinBox[operationalControl="true"]:disabled {{ background: {COLORS.chrome}; }}
    QComboBox[operationalField="true"] {{ background: {COLORS.app}; color: {COLORS.primary};
        border: {BORDER}px solid {COLORS.border}; border-radius: {RADIUS}px; padding: 3px 23px 3px 6px; }}
    QComboBox[operationalField="true"]:hover {{ background: {COLORS.hover}; }}
    QComboBox[operationalField="true"]:focus {{ border-color: {COLORS.focus}; }}
    QComboBox[operationalField="true"]:on {{ background: {COLORS.active}; }}
    QComboBox[operationalField="true"]:disabled {{ background: {COLORS.chrome};
        color: {COLORS.disabled}; border-color: {COLORS.divider}; }}
    QComboBox[operationalField="true"]::drop-down {{ subcontrol-origin: padding;
        subcontrol-position: top right; width: 22px; border: 0; }}
    QComboBox[operationalField="true"]::down-arrow {{
        image: url("{SCROLL_ARROW_PATH.as_posix()}/arrow-down.png"); width: 9px; height: 9px; }}
    QComboBox[operationalField="true"] QAbstractItemView {{ background: {COLORS.app};
        color: {COLORS.primary}; selection-background-color: {COLORS.active};
        selection-color: {COLORS.primary}; border: 1px solid {COLORS.border}; }}
    QListWidget[operationalList="true"] {{ background: {COLORS.caption}; color: {COLORS.app};
        border: 1px solid {COLORS.divider}; border-radius: {RADIUS}px; }}
    QListWidget[operationalList="true"]::item {{ padding: 2px 6px; }}
    QListWidget[operationalList="true"]::item:hover {{ background: {COLORS.focus}; color: {COLORS.app}; }}
    QListWidget[operationalList="true"]::item:selected {{ background: {COLORS.active}; color: {COLORS.primary}; }}
    QListWidget[operationalList="true"]::item:focus {{ border: 1px solid {COLORS.accent}; }}
    QListView#derivationPages {{ background: {COLORS.caption}; border: 1px solid {COLORS.divider};
        border-radius: {RADIUS}px; }}
    QListView#derivationPages QScrollBar {{ background: {COLORS.canvas}; }}
    QListView#derivationPages QScrollBar::handle {{ border-color: {COLORS.border}; }}
    QDialog#derivationDialog QPushButton, QLineEdit#derivationPageInput {{ padding: 1px 6px; }}
    QPushButton[primaryAction="true"]:enabled {{ background: {COLORS.accent}; }}
    QPushButton[primaryAction="true"]:hover:enabled {{ background: {COLORS.active}; }}
    QPushButton[primaryAction="true"]:pressed:enabled {{ background: {COLORS.pressed}; }}
    QFrame#derivationNotice {{ background: {COLORS.caption}; border: 1px solid {COLORS.divider};
        border-radius: {RADIUS}px; }}
    QLabel#derivationErrorHeading {{ color: {COLORS.warning}; font-weight: bold; }}
    QLabel[positiveOutcome="true"] {{ background: {COLORS.success}; color: {COLORS.primary}; }}
    QProgressBar[operationalControl="true"] {{ border: 1px solid {COLORS.border}; background: {COLORS.caption}; }}
    QProgressBar[operationalControl="true"]::chunk {{ background: {COLORS.accent}; }}
    """
