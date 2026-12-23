"""Commit-time fitting through the editor, service and PDF owner."""

import json
import subprocess
import sys

import pytest
from PySide6.QtCore import QPoint, Qt
from PySide6.QtGui import QTextCursor
from PySide6.QtTest import QTest

from pdf_annotator.app.main_window import MainWindow
from pdf_annotator.domain.annotation_commands import CommandContext, Redo, ResizeCallout, ResizeFreeText, Undo
from pdf_annotator.domain.errors import MutationErrorCode
from pdf_annotator.domain.geometry import PdfPoint, PdfRect
from pdf_annotator.domain.styles import FreeTextStyle
from pdf_annotator.domain.targets import RectTarget
from tests.conftest import close_window_discard, wait_until
from tests.test_m6_viewer import _open
from tests.test_save_m15 import inspect, save, submit


@pytest.mark.parametrize("callout", [False, True], ids=["box", "callout"])
def test_manual_resize_rejects_clipping_and_preserves_native_appearance(tmp_path, app, pdf_fixture_copy, callout):
    source = pdf_fixture_copy(tmp_path / "source.pdf", pages=1)
    window = MainWindow()
    window.resize(1100, 800)
    window.show()
    try:
        session, view = _open(window, source)
        view.set_zoom(1)
        anchor = PdfPoint(40, 100)

        def target(rect):
            return view._callout_target(0, rect, anchor) if callout else RectTarget(0, rect)

        def context():
            return CommandContext.create(session.document_id, session.document_generation)

        text = "Prima riga\n" + "testo da mandare a capo " * 8 + "fine"
        view._begin_text_box_editor(target(PdfRect(90, 100, 230, 160)), None, FreeTextStyle())
        editor = view._text_editor
        editor.setPlainText(text)
        cursor = editor.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.Start)
        cursor.movePosition(QTextCursor.MoveOperation.NextWord, QTextCursor.MoveMode.KeepAnchor)
        editor.setTextCursor(cursor)
        view.set_text_box_font_size(21)
        view.set_text_box_font_family("Courier")
        view.set_text_box_bold(True)
        view.set_text_box_italic(True)
        QTest.keyClick(editor, Qt.Key.Key_Return, Qt.KeyboardModifier.ControlModifier)
        wait_until(lambda: session.document_revision == 1)
        original, = session.annotations.values()
        key = original.annotation_id.value
        rect = original.target.text_rect if callout else original.target.rect
        resize = ResizeCallout if callout else ResizeFreeText
        valid = target(PdfRect(rect.x0, rect.y0, rect.x1 + 16, rect.y1 + 12))
        submit(window.manager, resize(context(), original.annotation_id, valid))
        assert session.annotations[key].target == valid
        assert session.annotations[key].rich_text == original.rich_text
        submit(window.manager, Undo(context()))
        before = session.annotations[key]
        assert before.target == original.target and before.auto_fit_width == original.auto_fit_width
        rev = session.document_revision
        history = (session.history_position, session.history_length, session.history_state_id)

        results = []
        window.manager.annotation_result.connect(results.append)
        if callout:
            view._set_selected_callout(key)
        else:
            view._set_selected_text_box(key)

        def point(x, y):
            return QPoint(*map(round, view.coordinate_mapper(0).canonical_to_viewport((x, y))))

        corner = point(rect.x1, rect.y1)
        undersized = point(rect.x0 + 80, rect.y0 + 26)
        QTest.mousePress(view.viewport(), Qt.MouseButton.LeftButton, pos=corner)
        QTest.mouseMove(view.viewport(), undersized, delay=2)
        QTest.mouseRelease(view.viewport(), Qt.MouseButton.LeftButton, pos=undersized)
        wait_until(lambda: bool(results))
        assert results[-1].error.code == MutationErrorCode.TEXT_OVERFLOW
        assert window.statusBar().currentMessage()
        assert not view.pending_text_boxes
        assert view._callout_move is None and view._text_box_move is None
        assert session.document_revision == rev and session.annotations[key] == before
        assert (session.history_position, session.history_length, session.history_state_id) == history

        submit(window.manager, Redo(context()))
        assert session.annotations[key].target == valid
        assert session.annotations[key].rich_text == original.rich_text
        destination = tmp_path / "resized.pdf"
        save(window.manager, session, destination)
        assert window.manager.request_close(session.document_id)
        wait_until(lambda: session.document_id not in window.manager.sessions)
        check = """import json, pymupdf, sys
with pymupdf.open(sys.argv[1]) as doc:
    page = doc[0]
    annotation, = page.annots()
    flags = pymupdf.TEXTFLAGS_TEXT & ~pymupdf.TEXT_PRESERVE_LIGATURES
    print(json.dumps([annotation.info['content'], annotation.get_text(flags=flags),
                      doc.xref_get_key(annotation.xref, 'RC')[1]]))
"""
        contents, appearance, markup = json.loads(subprocess.check_output(
            [sys.executable, "-c", check, str(destination)], timeout=30))
        assert contents == text
        assert "".join(appearance.split()) == "".join(text.split())
        assert all(css in markup for css in ("font-size:21pt", "Courier Std", "font-weight:bold", "font-style:italic"))
        reopened, _ = _open(window, destination)
        wait_until(lambda: reopened.inventory_complete)
        native, = reopened.annotation_inventory.values()
        box = valid.text_rect if callout else valid.rect
        actual = native.geometry.text_rect
        assert (actual.x0, actual.y0, actual.x1, actual.y1) == pytest.approx(
            (box.x0 - .5, box.y0 - .5, box.x1 + .5, box.y1 + .5), abs=.05)
        assert native.kind == ("callout" if callout else "text_box")
        if callout:
            tip = native.geometry.callout_line[0]
            assert (tip.x, tip.y) == pytest.approx((anchor.x, anchor.y), abs=.05)
    finally:
        close_window_discard(window)


@pytest.mark.parametrize("callout", [False, True], ids=["box", "callout"])
def test_fit_on_confirmation_then_preserve_manual_size(tmp_path, app, pdf_fixture_copy, callout):
    source = pdf_fixture_copy(tmp_path / "source.pdf", pages=1)
    window = MainWindow()
    window.resize(1100, 800)
    window.show()
    try:
        session, view = _open(window, source)
        geometry = session.pages[0]
        x, y = geometry.width_pt - 140, geometry.height_pt - 55
        draft = PdfRect(x, y, x + 140, y + 55)
        anchor = PdfPoint(x - 30, y - 30)
        style = FreeTextStyle()

        def target(rect):
            return view._callout_target(0, rect, anchor) if callout else RectTarget(0, rect)

        def box(model):
            if callout:
                assert model.target.anchor == anchor
                assert model.target == target(model.target.text_rect)
                return model.target.text_rect
            return model.target.rect

        def current():
            return session.annotations[identity]

        def context():
            return CommandContext.create(session.document_id, session.document_generation)

        def confirm_key(revision):
            QTest.keyClick(view._text_editor, Qt.Key.Key_Return, Qt.KeyboardModifier.ControlModifier)
            wait_until(lambda: session.document_revision == revision)

        view._begin_text_box_editor(target(draft), None, style)
        view._text_editor.setPlainText("Breve")
        assert view._editing_target == target(draft)
        confirm_key(1)
        identity = next(iter(session.annotations))
        short = current()
        assert 12 <= box(short).x1 - x < 75 and box(short).y1 - y < 40

        text = "Prima riga\n" + "testo da mandare a capo " * 8 + "fine"
        view._begin_text_box_editor(short.target, identity, short.style, short.text, short.rich_text)
        view._text_editor.setPlainText(text)
        cursor = view._text_editor.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.Start)
        cursor.movePosition(QTextCursor.MoveOperation.NextWord, QTextCursor.MoveMode.KeepAnchor)
        view._text_editor.setTextCursor(cursor)
        view.set_text_box_font_size(21)
        view.set_text_box_font_family("Courier")
        view.set_text_box_bold(True)
        view.set_text_box_italic(True)
        assert view._editing_target == short.target
        QTest.mouseClick(view.viewport(), Qt.MouseButton.LeftButton, pos=QPoint(10, 10))
        wait_until(lambda: session.document_revision == 2)
        long = current()
        fitted = box(long)
        assert fitted.x1 - fitted.x0 == pytest.approx(140)
        assert fitted.y0 < y and fitted.y1 <= geometry.height_pt
        assert long.text == text
        run = long.rich_text.runs[0]
        assert (run.font_family, run.font_size, run.bold, run.italic) == ("Courier", 21, True, True)

        submit(window.manager, Undo(context()))
        assert current().target == short.target and current().text == short.text
        submit(window.manager, Redo(context()))
        assert current().target == long.target and current().rich_text == long.rich_text
        # Resize to a wider box with room for the existing formatted text.
        manual = PdfRect(x - 20, fitted.y0 - 20, x + 140, fitted.y1)
        resize = ResizeCallout if callout else ResizeFreeText
        submit(window.manager, resize(context(), long.annotation_id, target(manual)))
        before = current()
        view.set_zoom(1.37)
        view._begin_text_box_editor(before.target, identity, before.style, before.text, before.rich_text)
        assert view._editor_rich_text() == before.rich_text
        view._text_editor.setPlainText("Poco")
        confirm_key(6)
        assert box(current()) == manual

        before = current()
        view._begin_text_box_editor(before.target, identity, before.style, before.text, before.rich_text)
        view._text_editor.setPlainText("parola " * 50 + "\n" + "larghezza" * 8 + "\nUltima riga")
        assert view._editing_target == before.target
        confirm_key(7)
        result = current()
        final = box(result)
        assert final.x1 - final.x0 == pytest.approx(manual.x1 - manual.x0)
        assert final.y1 - final.y0 > manual.y1 - manual.y0

        destination = tmp_path / "saved.pdf"
        save(window.manager, session, destination)
        assert inspect(destination)["text"] == inspect(source)["text"]
        assert window.manager.request_close(session.document_id)
        wait_until(lambda: session.document_id not in window.manager.sessions)
        appearance = subprocess.run(
            [sys.executable, "-c",
             "import pymupdf, sys\n"
             "with pymupdf.open(sys.argv[1]) as doc:\n"
             "    page = doc[0]\n"
             "    print(page.first_annot.get_text())",
             str(destination)], capture_output=True, text=True, check=True, timeout=30)
        assert "".join(appearance.stdout.split()) == "".join(result.text.split())
        reopened, _view = _open(window, destination)
        wait_until(lambda: reopened.inventory_complete)
        native, = reopened.annotation_inventory.values()
        actual = native.geometry.text_rect
        assert (actual.x0, actual.y0, actual.x1, actual.y1) == pytest.approx(
            (final.x0 - .5, final.y0 - .5, final.x1 + .5, final.y1 + .5), abs=.05)
        assert native.kind == ("callout" if callout else "text_box")
        assert native.capabilities.editable_text
        if callout:
            point = native.geometry.callout_line[0]
            assert (point.x, point.y) == pytest.approx((anchor.x, anchor.y), abs=.05)
        assert _view.external_interaction.request_editor(native)
        wait_until(lambda: _view._text_editor is not None)
        _view._text_editor.setPlainText("Breve dopo la riapertura")
        QTest.keyClick(_view._text_editor, Qt.Key.Key_Return, Qt.KeyboardModifier.ControlModifier)
        wait_until(lambda: reopened.document_revision == 1)
        assert reopened.annotation_inventory[native.logical_id].geometry == native.geometry
    finally:
        close_window_discard(window)


@pytest.mark.parametrize("callout", [False, True], ids=["box", "callout"])
def test_fit_is_zoom_independent_and_rejects_text_beyond_page(tmp_path, app, pdf_fixture_copy, callout):
    source = pdf_fixture_copy(tmp_path / "source.pdf", pages=1)
    window = MainWindow()
    window.resize(1100, 800)
    window.show()
    try:
        session, view = _open(window, source)
        rect = PdfRect(220, 110, 390, 160)
        target = view._callout_target(0, rect, PdfPoint(120, 80)) if callout else RectTarget(0, rect)
        results = []
        window.manager.annotation_result.connect(results.append)
        callout_drafts = []
        for revision, zoom in enumerate((.77, 1.53), 1):
            view.set_zoom(zoom)
            if callout:
                page = session.pages[0]
                callout_drafts.append(view._initial_callout_rect(
                    0, PdfPoint(page.width_pt - 1, page.height_pt - 1), target.anchor))
            view._begin_text_box_editor(target, None, FreeTextStyle(font_size=13.5))
            view._text_editor.setPlainText("Una frase\ncon due righe")
            QTest.keyClick(view._text_editor, Qt.Key.Key_Return, Qt.KeyboardModifier.ControlModifier)
            wait_until(lambda: session.document_revision == revision)
        first, second = session.annotations.values()
        assert first.target == second.target and first.rich_text == second.rich_text
        assert first.rich_text.runs[0].font_size == 13.5
        if callout:
            assert callout_drafts[0] == callout_drafts[1]

        view._begin_text_box_editor(first.target, first.annotation_id.value, first.style,
                                    first.text, first.rich_text)
        view._text_editor.setPlainText("Sì")
        QTest.keyClick(view._text_editor, Qt.Key.Key_Return, Qt.KeyboardModifier.ControlModifier)
        wait_until(lambda: session.document_revision == 3)
        shortened = session.annotations[first.annotation_id.value].target
        previous, current = ((first.target.text_rect, shortened.text_rect) if callout
                             else (first.target.rect, shortened.rect))
        assert current.x0 == previous.x0 and current.y0 == previous.y0
        assert current.x1 < previous.x1 and current.y1 < previous.y1

        text = "Una riga\n" * 200
        view._begin_text_box_editor(target, None, FreeTextStyle())
        view._text_editor.setPlainText(text)
        QTest.keyClick(view._text_editor, Qt.Key.Key_Return, Qt.KeyboardModifier.ControlModifier)
        wait_until(lambda: len(results) == 4 and view._text_editor is not None)
        assert results[-1].error.code.value == "text_overflow"
        assert session.document_revision == 3 and view._text_editor.toPlainText() == text
    finally:
        close_window_discard(window)
