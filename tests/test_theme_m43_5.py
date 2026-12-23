"""Verify the painted Qt theme in both application languages."""

import os
from pathlib import Path
from types import SimpleNamespace

import pytest
from PySide6.QtCore import QPoint, Qt, QTimer
from PySide6.QtGui import QColor, QPalette
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QLabel, QMessageBox, QPushButton, QToolButton

from pdf_annotator.app.derivation_dialog import DerivationDialog
from pdf_annotator.app.main_window import MainWindow
from pdf_annotator.app.theme import BORDER, COLORS
from tests.conftest import close_window_discard, wait_until
from tests.test_m6_viewer import _open
from tests.test_sticky_note_reader import note, note_pdf  # noqa: F401


def _grab(widget, language, name):
    pixmap = widget.grab()
    dpr = pixmap.devicePixelRatio()
    assert dpr == pytest.approx(float(os.environ.get("QT_SCALE_FACTOR", "1")))
    if output := os.environ.get("PDPDF_THEME_SCREENSHOTS"):
        path = Path(output)
        path.mkdir(parents=True, exist_ok=True)
        assert pixmap.save(str(path / f"{language}-{dpr * 100:.0f}-{name}.png"))
    return pixmap.toImage(), dpr


def _has_color(widget, color):
    image = widget.grab().toImage()
    expected = QColor(color).rgb()
    return any(image.pixel(x, y) == expected
               for y in range(image.height()) for x in range(image.width()))


def _foreground(widget):
    return widget.palette().color(widget.foregroundRole()).name()


@pytest.mark.parametrize("localized_window_options", ["en", "it"], indirect=True)
def test_shell_contrast_and_caption_join(localized_window_options, note_pdf, tmp_path, app):
    language = localized_window_options["ui_language"].code
    path = tmp_path / "notes.pdf"
    original = note_pdf.read_bytes()
    path.write_bytes(original)
    window = MainWindow(**localized_window_options)
    window.resize(1050, 780)
    window.show()
    try:
        session, view = _open(window, path)
        wait_until(lambda: session.inventory_complete)
        summary = note(session)
        dock = window.annotation_sidebar
        dock.toggleViewAction().trigger()
        view.select_inventory_annotation(summary.logical_id, reveal=True)
        wait_until(lambda: summary.logical_id in session.annotation_details)
        if dock.list.itemWidget(dock.list.currentItem()) is None:
            QTest.keyClick(dock.list, Qt.Key.Key_Return)
        card = dock.list.itemWidget(dock.list.currentItem())
        wait_until(lambda: dock.detail.isVisible() and
                   abs(dock.detail.viewport().height() - dock.detail.document().size().height()) <= 1)
        assert dock.windowTitle() == {"en": "Annotations", "it": "Annotazioni"}[language]
        assert _foreground(card.findChild(QLabel, "annotation_author")) == COLORS.primary.lower()
        assert _foreground(card.findChild(QPushButton)) == COLORS.primary
        assert dock.detail.palette().color(QPalette.ColorRole.Text).name() == COLORS.primary
        assert _has_color(dock.detail.viewport(), COLORS.primary)
        header_height = dock.list.viewport().mapTo(dock, QPoint()).y()
        assert header_height == window.chrome_menu_bar.height()
        image, dpr = _grab(window, language, "annotations")
        dock_edge = dock.mapTo(window, QPoint()).x()
        caption_top = dock.mapTo(window, QPoint()).y()
        seam = dock_edge - 2
        for y, expected in ((caption_top + 4, COLORS.accent),
                            (caption_top + header_height - BORDER - 2, COLORS.accent)):
            for x in range(seam, dock_edge + 5):
                assert image.pixelColor(round(x * dpr), round(y * dpr)) == QColor(expected)
        for x in (seam - 7, dock_edge + 5):
            y = caption_top + header_height - 0.5
            assert image.pixelColor(round(x * dpr), int(y * dpr)) == QColor(COLORS.canvas)

        dock.detail.selectAll()
        assert dock.detail.palette().color(QPalette.ColorRole.HighlightedText).name() == COLORS.primary
        assert _has_color(dock.detail.viewport(), COLORS.accent)
        assert _has_color(dock.detail.viewport(), COLORS.primary)
        _grab(window, language, "selected-text")
        arrow = card.findChild(QToolButton)
        assert arrow.arrowType() == Qt.ArrowType.UpArrow
        QTest.mouseClick(arrow, Qt.MouseButton.LeftButton)
        assert dock.list.itemWidget(dock.list.currentItem()) is None

        menu = window.file_menu
        menu.popup(window.chrome_menu_bar.mapToGlobal(QPoint(90, window.chrome_menu_bar.height())))
        wait_until(menu.isVisible)
        menu.setActiveAction(window.open_action)
        assert _has_color(menu, COLORS.app)
        assert _has_color(menu, COLORS.active)
        _grab(menu, language, "menu")
        menu.hide()

        observed = {}

        def capture_confirmation():
            dialog = QApplication.activeModalWidget()
            try:
                body = next(label for label in dialog.findChildren(QLabel) if label.text() == dialog.text())
                observed["foreground"] = _foreground(body)
                observed["background"] = _has_color(dialog, COLORS.app)
                observed["painted_text"] = _has_color(body, COLORS.primary)
                observed["buttons"] = tuple(dialog.button(button).text() for button in (
                    QMessageBox.StandardButton.Save, QMessageBox.StandardButton.Discard,
                    QMessageBox.StandardButton.Cancel))
                _grab(dialog, language, "unsaved")
            finally:
                dialog.reject()

        QTimer.singleShot(0, capture_confirmation)
        window._close_choice(SimpleNamespace(canonical_path=path))
        assert observed == {
            "foreground": COLORS.primary, "background": True, "painted_text": True,
            "buttons": {"en": ("Save", "Don't Save", "Cancel"),
                        "it": ("Salva", "Non salvare", "Annulla")}[language],
        }

        dialog = DerivationDialog(window.manager, session.document_id, window)
        dialog.show()
        wait_until(dialog.isVisible)
        try:
            assert _foreground(dialog.instruction) == COLORS.app.lower()
            assert not dialog.primary.isEnabled()
            assert _foreground(dialog.primary) == COLORS.disabled
            dialog.field.setText("2")
            assert dialog.primary.isEnabled()
            assert _foreground(dialog.primary) == COLORS.primary
            assert _has_color(dialog.primary, COLORS.accent)
            assert dialog.field.palette().color(QPalette.ColorRole.Text).name() == COLORS.primary
            dialog.field.setFocus()
            dialog.field.selectAll()
            assert dialog.field.palette().color(QPalette.ColorRole.HighlightedText).name() == COLORS.primary
            assert _has_color(dialog, COLORS.canvas)
            _grab(dialog, language, "operational-dialog")
        finally:
            dialog.reject()
    finally:
        close_window_discard(window)
    assert path.read_bytes() == original
