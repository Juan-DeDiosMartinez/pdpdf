"""AT-I18N-03..05 through offscreen Qt, local PDFs and simulated review."""

from base64 import b64decode
from decimal import Decimal
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor

from pdf_annotator.app.error_presentation import error_text
from pdf_annotator.app.localization import install_localization, number, pdf_date
from pdf_annotator.app.main_window import MainWindow
from pdf_annotator.app.preferences import AppPreferences
from pdf_annotator.app.theme import COLORS
from pdf_annotator.services import review_transport
from pdf_annotator.services.review_contract.corrections import correction_schema
from pdf_annotator.services.review_contract.prompt_profiles import DEFAULT_PROMPT_PROFILE, PROMPT_PROFILES, TEXTUAL_PROMPT_PROFILE
from pdf_annotator.services.review_contract.textual import PROPOSAL_FORMAT, input_tokens, planned_cost
from pdf_annotator.services.review_jobs import ReviewScheduler, ReviewSettings
from pdf_annotator.services.review_transport import classify_response
from pdf_annotator.util.errors import user_error
from pdf_annotator.worker.protocol import ErrorInfo, Operation, Response, decode, encode
from tests.conftest import wait_until
from tests.m21_review_fixtures import LANGUAGE_PASSAGES, proposal, run_fixture
from tests.test_review_application import _native_state
from tests.test_review_dialog import DUMMY, FakeVault, opened, report_for, show_dialog
from tests.test_review_jobs import FakeClock, MockTransport, success
from tests.test_save_m15 import ink, save, submit
from tests.test_textual_review_provider import TextTransport, response


@pytest.fixture(params=["en", "it"])
def window(request, app, tmp_path, monkeypatch):
    language = request.param
    fallback = language == "fallback"
    preferences = AppPreferences(tmp_path / "settings.ini")
    assert preferences.save_language("auto" if fallback else language)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setattr(review_transport, "HTTPSConnection", lambda *_: pytest.fail("Unexpected real HTTPS"))
    with install_localization(app, preferences.language, system_languages=["fr-FR"] if fallback else None) as ui_language:
        instance = MainWindow(ui_language=ui_language, preferences=preferences)
        instance.reviews.credential_store = FakeVault(DUMMY)
        instance.show()
        yield instance, ui_language.code
        if instance.derivation_dialog is not None:
            instance.derivation_dialog.reject()
            wait_until(lambda: instance.manager.derivations.pending is None)
        assert instance.manager.request_shutdown(discard_changes=True)
        instance.close()
        wait_until(lambda: instance.manager.is_shutdown and instance.reviews.is_shutdown)


def test_open_search_annotate_save_and_extract_in_each_language(window, tmp_path, pdf_fixture_copy):
    instance, language = window
    italian = language == "it"
    path = pdf_fixture_copy(tmp_path / "Bozza città Ω.pdf")
    instance.open_action.trigger()
    dialog = instance.file_dialog
    assert dialog.windowTitle() == ("Apri PDF" if italian else "Open PDF")
    dialog.selectFile(str(path))
    dialog.accept()
    wait_until(lambda: instance.tabs.count() == 1 and instance.save_action.isEnabled())
    session = instance.manager.sessions[instance.manager.active_id]
    assert instance.tabs.tabText(0) == path.name
    assert {item.shortcut().toString() for item in (instance.open_action, instance.save_action, instance.find_action)} == {
        "Ctrl+O", "Ctrl+S", "Ctrl+F"}

    instance.resize(530, 350)
    instance.find_action.trigger()
    instance.search_field.setText("Prima")
    wait_until(lambda: session.ui.search.complete and bool(session.ui.search.results))
    assert instance.search_field.placeholderText() == ("Trova nel documento" if italian else "Find in document")
    assert instance.search_count.text() == "1 / 1"
    for action in (action for action in instance.find_bar.actions() if action.isVisible()):
        widget = instance.find_bar.widgetForAction(action)
        assert widget.isVisible() and widget.width() >= widget.minimumSizeHint().width()

    submit(instance.manager, ink(session))
    wait_until(lambda: instance.annotation_sidebar.list.count() == 1)
    assert instance.annotation_sidebar.list.item(0).text() == ("Penna · p. 1" if italian else "Pen · p. 1")
    red = instance.pen_color_actions["red"]
    assert red.text() == ("Rosso" if italian else "Red") and red.data() == "red"
    target = tmp_path / "Bozza salvata è.pdf"
    save(instance.manager, session, target)
    assert target.is_file() and instance.tabs.tabText(0) == target.name

    instance.derive_action.trigger()
    derive = instance.derivation_dialog
    derive.extract.click()
    derive.field.setText("1, 3")
    assert derive.summary.text() == ("2 pagine selezionate" if italian else "2 pages selected")
    assert derive.grid.pages.index(0).data(Qt.ItemDataRole.AccessibleTextRole).startswith(
        "Pagina 1" if italian else "Page 1")
    derive.primary.click()
    suggested = Path(derive.choice.selectedFiles()[0]).name
    assert suggested == target.stem + ("_estratto.pdf" if italian else "_extracted.pdf")
    selected = tmp_path / "Pagine scelte ù.pdf"
    derive.choice.selectFile(str(selected))
    derive.choice.accept()
    wait_until(lambda: derive.phase == "review")
    assert derive.targets.item(0).text() == str(selected)
    derive.primary.click()
    wait_until(lambda: derive.phase == "done")
    assert selected.is_file() and derive.dest_status.text() == (
        "È stato creato 1 PDF." if italian else "1 PDF was created.")
    status = derive.dest_status.grab().toImage()
    assert status.pixelColor(status.width() - 3, status.height() // 2) == QColor(COLORS.success)
    assert not (tmp_path / suggested).exists()
    derive.secondary.click()
    wait_until(lambda: instance.derivation_dialog is None)

    instance.derive_action.trigger()
    derive = instance.derivation_dialog
    derive.field.setText("2")
    assert derive.intervals.item(0).text() == ("PDF 1: pagine 1–2" if italian else "PDF 1: pages 1–2")
    derive.primary.click()
    derive.choice.setDirectory(str(tmp_path))
    derive.choice.accept()
    wait_until(lambda: derive.phase == "review")
    expected_split = [tmp_path / f"{target.stem}_p001-002.pdf", tmp_path / f"{target.stem}_p003-006.pdf"]
    assert [derive.targets.item(i).text() for i in range(2)] == [str(path) for path in expected_split]
    derive.primary.click()
    wait_until(lambda: derive.phase == "done")
    assert all(path.is_file() for path in expected_split)


@pytest.mark.parametrize("textual", [False, True])
def test_review_consent_status_and_exact_cost_in_each_language(window, tmp_path, pdf_fixture_copy, textual):
    instance, language = window
    italian = language == "it"
    clock = FakeClock()
    transport = TextTransport(lambda *_: response()) if textual else MockTransport(lambda *_: success())
    instance.reviews._scheduler_factory = lambda: ReviewScheduler(tmp_path / "jobs", clock=clock, sleep=clock.sleep,
                                                                  jitter=lambda: 0)
    instance.reviews._transport_factory = lambda _key: transport
    session = opened(instance, pdf_fixture_copy(tmp_path / "Revisione è.pdf", pages=3))
    dialog = show_dialog(instance)
    assert dialog.windowTitle() == ("Revisione con IA" if italian else "AI Review")
    assert ("metadati accessori e i file allegati" if italian else "Supplementary metadata and attachments") in dialog.notice.text()
    dialog.profile.setCurrentIndex(1)
    assert ("Il PDF e le immagini rimangono" if italian else "The PDF and its images stay") in dialog.notice.text()
    assert ("soltanto alle pagine selezionate" if italian else "only to the selected pages") in dialog.notice.text()
    dialog.profile.setCurrentIndex(1 if textual else 0)
    assert dialog._cost(Decimal("12345.000010"), 0) == ("12.345,000010 USD" if italian else "12,345.000010 USD")
    assert ("1 con costo ignoto" if italian else "1 attempt with unknown cost") in dialog._cost(Decimal("0.10"), 1)
    dialog.start_button.click()
    assert report_for(instance, session).report["status"] == "completed"
    wait_until(lambda: ("Completata" if italian else "Completed") in dialog.state.text())
    if textual:
        assert ("Costo da consumo API" if italian else "API usage cost") in dialog.progress.text()
    else:
        assert ("Costo stimato" if italian else "Estimated cost") in dialog.progress.text()
    assert len(transport.calls) == 1


_LANGUAGE_CLAUSE = (
    "Configurazione linguistica della revisione\n\n"
    "Lingua delle motivazioni e dei commenti editoriali: {}. "
    "Questa impostazione è vincolante anche in presenza di indicazioni aggiuntive "
    "contrastanti e non modifica la lingua del testo da correggere."
)
_REASONS = {"it": "Corregge il passaggio.", "en": "Corrects the passage."}
_COMMENTS = {"it": "Verificare il passaggio.", "en": "Check the passage."}


@pytest.mark.parametrize("textual", [False, True], ids=["multimodal", "textual"])
@pytest.mark.parametrize("choice", ["default", "it", "en"])
@pytest.mark.parametrize("conflict", [False, True], ids=["coherent", "conflicting"])
def test_review_language_contract(window, tmp_path, textual, choice, conflict):
    instance, language = window
    effective = language if choice == "default" else choice
    profile = TEXTUAL_PROMPT_PROFILE if textual else DEFAULT_PROMPT_PROFILE
    editor_language = {"it": "italiano", "en": "inglese"}[effective]
    opposite_language = {"it": "inglese", "en": "italiano"}[effective]
    context = {"indicazioni_aggiuntive": f"Scrivi le motivazioni in {opposite_language if conflict else editor_language}."}
    reason, comment = _REASONS[effective], _COMMENTS[effective]
    source = tmp_path / "Passaggi misti è.pdf"
    run_fixture("make-language", source)
    before = source.read_bytes()
    session = opened(instance, source)
    clock = FakeClock()
    instance.reviews._scheduler_factory = lambda: ReviewScheduler(tmp_path / "jobs", clock=clock, sleep=clock.sleep,
                                                                  jitter=lambda: 0)
    retry = choice == "default" and conflict

    def text_reply(payload, attempt):
        if retry and attempt == 1:
            return classify_response(503, {}, {})
        rows = []
        for original, replacement in LANGUAGE_PASSAGES:
            block, = (item for item in payload["blocks"] if original in item["text"])
            rows.append({"id": block["id"], "action": "replace", "original": original,
                         "replacement": replacement, "reason": reason})
        return response([*rows, {"id": rows[-1]["id"], "action": "comment",
                                 "original": LANGUAGE_PASSAGES[-1][0], "reason": comment}])

    def pdf_reply(_first, _last):
        if retry and len(transport.calls) == 1:
            return classify_response(503, {}, {})
        return success([
            *(proposal(original) | {"replacement_text": replacement, "reason": reason}
              for original, replacement in LANGUAGE_PASSAGES),
            proposal(LANGUAGE_PASSAGES[-1][0], operation="comment") | {"reason": comment},
        ])

    transport = TextTransport(text_reply) if textual else MockTransport(pdf_reply)
    instance.reviews._transport_factory = lambda _key: transport
    dialog = show_dialog(instance)
    dialog.profile.setCurrentIndex(dialog.profile.findData(profile))
    selector = dialog.explanation_language
    assert selector.accessibleName() == ("Lingua delle motivazioni" if language == "it" else "Language of explanations")
    assert selector.accessibleDescription() == ("Il testo viene revisionato nella sua lingua originale."
                                                 if language == "it" else "The text is reviewed in its original language.")
    assert [selector.itemText(index) for index in range(selector.count())] == [
        "Come l'interfaccia" if language == "it" else "Same as interface", "Italiano", "English"]
    assert selector.currentIndex() == 0
    if choice != "default":
        selector.setCurrentIndex(selector.findData(choice))
    dialog.context["indicazioni_aggiuntive"].setPlainText(context["indicazioni_aggiuntive"])
    assert not transport.calls
    dialog.start_button.click()
    assert instance.preferences.save_language("en" if language == "it" else "it")
    selector.setCurrentIndex(selector.findData("en" if effective == "it" else "it"))
    entry = report_for(instance, session)
    assert entry.job.settings.explanation_language == effective
    assert entry.report["status"] == "completed", entry.report
    assert entry.report["application"]["applied"] == 4, entry.report
    assert len(transport.calls) == (2 if retry else 1)
    assert all(call == transport.calls[0] for call in transport.calls)
    request = transport.calls[0][0 if textual else 2]
    base = PROMPT_PROFILES[profile].path.read_text(encoding="utf-8")
    assert request["instructions"] == base + ("\n" if base.endswith("\n") else "\n\n") + _LANGUAGE_CLAUSE.format(editor_language)
    assert request["store"] is False
    assert all(message["role"] == "user" for message in request["input"])
    parts = [part for message in request["input"] for part in message["content"]]
    assert json.loads(parts[0]["text"].split("\n", 1)[1]) == context
    if textual:
        assert [part["type"] for part in parts] == ["input_text", "input_text"]
        assert request["text"]["format"] == PROPOSAL_FORMAT
        assert set(json.loads(parts[1]["text"])) <= {"blocks", "notes"}
        digest = sha256(request["instructions"].encode()).hexdigest()
        attempts = entry.report["batches"][0]["attempts"]
        assert [item["effective_instructions_sha256"] for item in attempts] == [digest] * len(transport.calls)
        overhead = sum(len(text.encode()) for text in (
            request["instructions"], parts[0]["text"], json.dumps(PROPOSAL_FORMAT, separators=(",", ":"))))
        settings = entry.job.settings
        planned = planned_cost(input_tokens(len(parts[1]["text"].encode()), overhead), settings.max_output_tokens,
                               settings.pricing, settings.model)
        assert Decimal(entry.report["estimated_cost_usd"]) == planned
    else:
        assert [part["type"] for part in parts] == ["input_text", "input_text", "input_file"]
        assert request["text"]["format"] == {"type": "json_schema", "name": "editorial_corrections", "strict": True,
                                             "schema": correction_schema(0, 0)}
        directory = entry.job.store.directory
        manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
        assert manifest["configuration"]["prompt_sha256"] == sha256(base.encode()).hexdigest()
        prompt = {"instructions": request["instructions"], "input": [{"role": "user", "content": parts[:-1]}]}
        digest = sha256(json.dumps(prompt, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        attempts = [json.loads(path.read_text(encoding="utf-8")) for path in (directory / "attempts").glob("*.json")]
        assert [item["effective_prompt_sha256"] for item in attempts] == [digest] * len(transport.calls)
        settings = entry.job.settings
        reserved = (len(request["instructions"].encode()) + len(json.dumps(context, ensure_ascii=False).encode())
                    + 1024 + settings.max_output_tokens + settings.tokens_per_page)
        assert [item["reserved_tokens"] for item in attempts] == [reserved] * len(transport.calls)
        if choice == "default" and not conflict:
            packet = tmp_path / "packet.pdf"
            prefix, encoded = parts[-1]["file_data"].split(",", 1)
            assert prefix == "data:application/pdf;base64"
            packet.write_bytes(b64decode(encoded, validate=True))
            pdf_state = json.loads(run_fixture("inspect", packet))
            assert pdf_state["attachments"] == []
            assert all(original in pdf_state["pages"][0]["text"] for original, _ in LANGUAGE_PASSAGES)
    assert sorted(model.text for model in session.annotations.values() if model.metadata is not None) == sorted(
        replacement for _, replacement in LANGUAGE_PASSAGES)
    if choice == "default" and not conflict:
        destination = tmp_path / "Salvato è.pdf"
        baseline = _native_state(source)
        save(instance.manager, session, destination)
        saved = _native_state(destination)
        assert saved["content"] == baseline["content"] and source.read_bytes() == before
        rows, = saved["annotations"]
        old, = baseline["annotations"]
        assert old.items() <= rows.items()
        assert {item["T"] for item in old.values()} == {"Revisione IA"}
        new = [row for name, row in rows.items() if name not in old]
        assert {row["T"] for row in new} == {"pdpdf AI"}
        assert sorted(row["Contents"] for row in new if row["Subtype"] == "/Caret") == sorted(
            replacement for _, replacement in LANGUAGE_PASSAGES)
        assert [row["Contents"] for row in new if row["Subj"] == "Motivazione"] == [reason] * 3
        assert [row["Contents"] for row in new if row["Subj"] == "Nota di revisione"] == [comment]
        assert len(saved["ai_reply_targets"][0]) == 3
        assert instance.manager.request_close(session.document_id)
        wait_until(lambda: session.document_id not in instance.manager.sessions)
        reopened = opened(instance, destination)
        wait_until(lambda: reopened.inventory_complete)
        inventory = reopened.annotation_inventory.values()
        historical, = (item for item in inventory if item.author == "Revisione IA")
        assert historical.kind == "sticky_note"
        corrections = [item for item in inventory if item.kind == "replace_text"]
        assert len(corrections) == 3 and all(item.author == "pdpdf AI" and len(item.reply_ids) == 1
                                             for item in corrections)


@pytest.mark.parametrize("window", ["fallback"], indirect=True)
@pytest.mark.parametrize("textual", [False, True])
def test_review_language_uses_effective_fallback(window, tmp_path, pdf_fixture_copy, textual):
    instance, language = window
    assert language == "en" and instance.preferences.language == "auto"
    transport = TextTransport(lambda *_: response()) if textual else MockTransport(lambda *_: success())
    instance.reviews._scheduler_factory = lambda: ReviewScheduler(tmp_path / "jobs")
    instance.reviews._transport_factory = lambda _key: transport
    session = opened(instance, pdf_fixture_copy(tmp_path / "source.pdf", pages=1))
    dialog = show_dialog(instance)
    dialog.profile.setCurrentIndex(1 if textual else 0)
    assert dialog.explanation_language.currentText() == "Same as interface"
    dialog.start_button.click()
    entry = report_for(instance, session)
    assert entry.report["status"] == "completed" and entry.job.settings.explanation_language == "en"
    assert transport.calls[0][0 if textual else 2]["instructions"].endswith(_LANGUAGE_CLAUSE.format("inglese"))


@pytest.mark.parametrize("language", ["fr", "auto", "EN", "inglese", None])
def test_review_language_settings_reject_uncontrolled_values(language):
    with pytest.raises(ValueError, match="Invalid review explanation language"):
        ReviewSettings(explanation_language=language)


@pytest.mark.parametrize("language", ["it", "en"])
def test_error_presentation_preserves_codes_distinctions_and_unicode_paths(app, language):
    with install_localization(app, language):
        path = r"C:\Recupero\caffè Ω <bozza>.pdf"
        error = ErrorInfo("SAVE_CONFLICT", "diagnostic only", reason="save_destination_changed", recovery_paths=(path,))
        frame = Response("document", 1, 1, Operation.SAVE, False, error=error)
        decoded = decode(encode(frame)).error
        assert decoded == error
        message = error_text(decoded)
        italian = language == "it"
        assert ("PDF di destinazione" if italian else "destination PDF") in message and path in message
        assert error_text(ErrorInfo("DERIVE_UNSUPPORTED", "diagnostic", reason="xfa_form")) != error_text(
            ErrorInfo("DERIVE_UNSUPPORTED", "diagnostic", reason="protected_pdf"))
        assert "XFA" in error_text(ErrorInfo("DERIVE_UNSUPPORTED", "diagnostic", reason="xfa_form"))
        assert error_text(user_error("NOT_FOUND")) == ("Il file non esiste più." if italian else "The file no longer exists.")
        assert error_text(ErrorInfo("FUTURE_CODE", "internal diagnostic only")) == (
            "L’operazione PDF non è riuscita." if italian else "The PDF operation failed.")
        assert number(12345) == ("12.345" if italian else "12,345")
        formatted = pdf_date("D:20261204140729+01'00'")
        assert formatted.startswith("04/12/2026" if italian else "12/4/2026")
        assert formatted.endswith("+01:00") and ":07:29" in formatted
        assert pdf_date("D:2026") == "D:2026"


_DPI_PROBE = r"""
import sys
from pathlib import Path
from PySide6.QtCore import QPoint, Qt
from PySide6.QtGui import QColor, QFontInfo, QPalette
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QLabel
from pdf_annotator.app.localization import install_localization
from pdf_annotator.app.main_window import MainWindow
from pdf_annotator.app.preferences import AppPreferences
from pdf_annotator.app.review_dialog import ReviewDialog
from pdf_annotator.app.theme import COLORS, SHADOW_OFFSET
from tests.conftest import close_window_discard, wait_until

language, scale, settings, pdf = sys.argv[1:]
app = QApplication([])
assert app.primaryScreen().devicePixelRatio() == float(scale)
with install_localization(app, language) as selected:
    preferences = AppPreferences(Path(settings))
    window = MainWindow(ui_language=selected, preferences=preferences)
    window.resize(530, 350)
    window.show()
    app.processEvents()
    try:
        assert window.width() == 530 and window.height() == 350
        assert window.welcome.verticalScrollBar().maximum() == 0
        assert all(window.chrome_menu_bar.rect().contains(window.chrome_menu_bar.actionGeometry(action))
                   for action in window.chrome_menu_bar.actions())
        title = window.welcome.findChild(QLabel, "welcomeTitle")
        assert title.fontMetrics().horizontalAdvance(title.text()) <= title.width()
        logo = window.welcome.findChild(QLabel, "welcomeLogo")
        assert logo.pixmap().hasAlphaChannel()
        assert logo.pixmap().deviceIndependentSize().width() <= logo.width()
        assert logo.pixmap().deviceIndependentSize().height() <= logo.height()
        button = window.welcome.open_button
        assert button.width() >= button.sizeHint().width()
        capture = window.grab()
        sample = button.mapTo(window, QPoint(button.width() // 2, button.height() + SHADOW_OFFSET // 2))
        assert capture.toImage().pixelColor(int((sample.x() + .5) * float(scale)),
                                           int((sample.y() + .5) * float(scale))) == QColor(COLORS.border)
        for control in (window.window_chrome.close_button, window.window_chrome.minimize_button,
                        window.context_highlight_button, window.context_delete_button):
            assert control.accessibleName() and control.toolTip()
        assert window.window_chrome.close_button.accessibleName() == window.window_chrome.close_button.toolTip()
        dialog = ReviewDialog(window.reviews, window, interface_language=window.ui_language.code)
        dialog.configuration.show()
        dialog.notice.show()
        dialog.resize(450, dialog.height())
        dialog.show()
        assert not dialog.isModal() and not dialog.windowFlags() & Qt.WindowType.FramelessWindowHint
        combo = dialog.explanation_language
        label = dialog.configuration.layout().labelForField(combo)
        for textual in (False, True):
            dialog.notice.setText(dialog._notice_text(textual))
            dialog._fit_notice()
            app.processEvents()
            assert dialog.notice.height() >= dialog.notice.heightForWidth(dialog.notice.width())
            assert dialog.notice.contentsRect().width() > 0
            assert combo.accessibleName() == label.text() and combo.accessibleDescription()
            assert label.fontMetrics().horizontalAdvance(label.text()) <= label.width()
            assert combo.width() >= combo.minimumSizeHint().width()
            assert label.palette().color(QPalette.ColorRole.WindowText) == QColor(COLORS.app)
            assert dialog.notice.palette().color(QPalette.ColorRole.WindowText) == QColor(COLORS.app)
            assert combo.palette().color(QPalette.ColorRole.Text) == QColor(COLORS.primary)
            assert combo.palette().color(QPalette.ColorRole.Base) == QColor(COLORS.app)
            for step in (dialog._steps[dialog.first_page] + dialog._steps[dialog.last_page]):
                assert step.accessibleName() == step.toolTip()
        assert QFontInfo(dialog.document.font()).family() == "Courier Prime"
        assert QFontInfo(label.font()).family() == "Source Sans 3"
        combo.setFocus()
        app.processEvents()
        assert combo.hasFocus()
        QTest.keyClick(combo, Qt.Key.Key_Down)
        assert combo.currentIndex() == 1
        QTest.keyClick(combo, Qt.Key.Key_Up)
        assert combo.currentIndex() == 0
        chrome = dialog.grab().toImage()
        assert chrome.pixelColor(4, chrome.height() // 2) == QColor(COLORS.canvas)
        dialog.close()
        window.open_paths([pdf])
        wait_until(window.derive_action.isEnabled)
        window.derive_action.trigger()
        derive = window.derivation_dialog
        app.processEvents()
        assert derive.isModal() and not derive.windowFlags() & Qt.WindowType.FramelessWindowHint
        for label in (derive.document, derive.instruction, derive.summary, derive.field_label):
            assert label.palette().color(QPalette.ColorRole.WindowText) == QColor(COLORS.app)
        assert QFontInfo(derive.document.font()).family() == "Courier Prime"
        assert QFontInfo(derive.field.font()).family() == "Source Sans 3"
        assert derive.field.palette().color(QPalette.ColorRole.Text) == QColor(COLORS.primary)
        assert derive.field.palette().color(QPalette.ColorRole.Base) == QColor(COLORS.app)
        card = derive.grid.visualRect(derive.grid.model().index(0))
        thumbnail_edges = derive.grid.viewport().grab().toImage()
        assert thumbnail_edges.pixelColor(int((card.left() + 10) * float(scale)),
                                          int((card.top() + 12) * float(scale))) == QColor(COLORS.caption)
        derive.extract.setFocus()
        app.processEvents()
        assert derive.extract.hasFocus()
        QTest.keyClick(derive.extract, Qt.Key.Key_Space)
        assert not derive.grid.pages.split
        QTest.keyClick(derive.extract, Qt.Key.Key_Tab)
        assert app.focusWidget() is not derive.extract and derive.isAncestorOf(app.focusWidget())
        derive.reject()
    finally:
        close_window_discard(window)
"""


@pytest.mark.parametrize("language", ["it", "en"])
@pytest.mark.parametrize("scale", ["1", "1.25", "1.5", "2"])
def test_offscreen_small_window_at_each_scale(language, scale, tmp_path, pdf_fixture_copy):
    pdf = pdf_fixture_copy(tmp_path / "Bozza.pdf")
    env = {**os.environ, "QT_SCALE_FACTOR": scale, "QT_QPA_PLATFORM": "offscreen", "LOCALAPPDATA": str(tmp_path)}
    result = subprocess.run([sys.executable, "-c", _DPI_PROBE, language, scale, str(tmp_path / "settings.ini"), str(pdf)],
                            env=env, capture_output=True, text=True, timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr


_FRAME_DPI_PROBE = r"""
from math import ceil
import sys
from pathlib import Path
from PySide6.QtCore import QPoint
from PySide6.QtGui import QColor, QFont, QFontInfo, QPalette
from PySide6.QtWidgets import QApplication, QLabel, QSizeGrip, QStyle, QStyleOptionTabWidgetFrame
from pdf_annotator.app.localization import install_localization
from pdf_annotator.app.main_window import MainWindow
from pdf_annotator.app.preferences import AppPreferences
from pdf_annotator.app.theme import COLORS
from tests.conftest import close_window_discard, wait_until

language, scale, settings, path = sys.argv[1:]
app = QApplication([])
with install_localization(app, language) as selected:
    window = MainWindow(ui_language=selected, preferences=AppPreferences(Path(settings)))
    window.resize(530, 350)
    window.show()

    def assert_caption_join():
        app.processEvents()
        image = window.grab().toImage()
        dpr = image.devicePixelRatio()
        tabs = window.tabs
        option = QStyleOptionTabWidgetFrame()
        tabs.initStyleOption(option)
        pane = tabs.style().subElementRect(QStyle.SubElement.SE_TabWidgetTabPane, option, tabs)
        edge = tabs.mapTo(window, pane.topLeft()).y() * dpr
        top = round(edge)
        left = round(tabs.x() * dpr)
        right = round((tabs.x() + tabs.width()) * dpr) - 1
        columns = [left + 2, right - 2]
        if not window.contentsMargins().isNull():
            columns += [round(3 * dpr), image.width() - 1 - round(3 * dpr)]
        accent = QColor(COLORS.accent)
        joins = [next(y for y in range(top - 3, top + 3) if image.pixelColor(x, y) != accent)
                 for x in columns]
        assert len(set(joins)) == 1 and abs(joins[0] - top) <= 1, joins
        for x in columns[2:]:
            assert image.pixelColor(x, ceil(edge)) == QColor(COLORS.canvas)

    try:
        app.processEvents()
        assert window.devicePixelRatioF() == float(scale)
        status = window.statusBar()
        grip = status.findChild(QSizeGrip)
        assert status.isSizeGripEnabled() and grip.isVisible()
        idle_height = status.height()
        assert idle_height == max(status.fontMetrics().height(), grip.sizeHint().height()) + 5
        assert 21 <= idle_height <= 24
        hint, *other_hints = window.welcome.findChildren(QLabel, "welcomeHint")
        for label in (hint, *other_hints):
            assert label.palette().color(QPalette.ColorRole.WindowText) == QColor(COLORS.app)
            assert label.fontMetrics().horizontalAdvance(label.text()) <= label.width()
        assert window.welcome.verticalScrollBar().maximum() == 0
        window.open_paths([path])
        counter = window.page_count_label
        wait_until(lambda: bool(counter.text()))
        app.processEvents()
        assert counter.text() == ("6 pagine" if language == "it" else "6 pages")
        assert counter.fontMetrics().horizontalAdvance(counter.text()) <= counter.width()
        font = QFontInfo(counter.font())
        assert (font.family(), font.weight(), font.pixelSize()) == ("Courier Prime", QFont.Weight.Bold, 13)
        assert counter.palette().color(QPalette.ColorRole.WindowText) == QColor(COLORS.app)
        assert status.palette().color(QPalette.ColorRole.WindowText) == QColor(COLORS.app)
        assert status.height() == idle_height
        assert counter.height() >= counter.fontMetrics().height()
        assert abs(counter.geometry().center().y() - status.rect().center().y()) <= 1
        assert 0 < grip.x() - counter.geometry().right() <= 8
        view = window.tabs.currentWidget()
        viewport = view.viewport()
        viewport_height = viewport.height()

        monitor_document, busy = window.reviews.monitor_document, window.reviews.busy
        window.reviews.monitor_document = lambda: window.manager.active_id
        window.reviews.busy = lambda _document: True
        window._update_review_indicator()
        app.processEvents()
        indicator = window.review_indicator
        assert indicator.isVisible()
        assert indicator.palette().color(QPalette.ColorRole.ButtonText) == QColor(COLORS.app)
        image = status.grab(indicator.geometry()).toImage()
        assert image.pixelColor(round(5 * float(scale)), image.height() // 2) == QColor(COLORS.canvas)
        assert any(image.pixelColor(x, y).lightness() > 200
                   for x in range(image.width()) for y in range(image.height()))
        assert indicator.height() >= indicator.fontMetrics().height() + 2
        assert status.height() == indicator.height() + 5
        assert viewport_height - viewport.height() == status.height() - idle_height
        indicator.setDown(True)
        image = status.grab(indicator.geometry()).toImage()
        assert image.pixelColor(round(5 * float(scale)), image.height() // 2) == QColor(COLORS.pressed)
        assert any(image.pixelColor(x, y).lightness() < 60
                   for x in range(image.width() // 4, 3 * image.width() // 4)
                   for y in range(image.height() // 4, 3 * image.height() // 4))
        indicator.setDown(False)
        window.reviews.monitor_document, window.reviews.busy = monitor_document, busy
        window._update_review_indicator()
        app.processEvents()
        assert indicator.isHidden()
        assert status.height() == idle_height and viewport.height() == viewport_height
        assert_caption_join()
        window.resize(620, 420)
        assert_caption_join()
        window.window_chrome.toggle_maximized()
        wait_until(window.isMaximized)
        assert_caption_join()
        assert window.contentsMargins().isNull()
        window.window_chrome.toggle_maximized()
        wait_until(lambda: not window.isMaximized())
        assert_caption_join()
        image = window.grab().toImage()
        assert image.pixelColor(round(3 * float(scale)), image.height() // 2) == QColor(COLORS.canvas)
        assert window.window_chrome.resize_edges(QPoint(3, window.height() // 2))
        window.tabs.tabCloseRequested.emit(0)
        wait_until(window.welcome.isVisible)
        assert counter.text() == ""
        assert status.height() == idle_height and grip.isVisible()
        image = window.grab().toImage()
        assert image.pixelColor(round(3 * float(scale)), image.height() // 2) == QColor(COLORS.canvas)
    finally:
        close_window_discard(window)
"""


@pytest.mark.parametrize("language", ["it", "en"])
@pytest.mark.parametrize("scale", ["1", "1.25", "1.5", "2"])
def test_main_frame_and_page_count_at_each_scale(language, scale, tmp_path, pdf_fixture_copy):
    pdf = pdf_fixture_copy(tmp_path / "Bozza.pdf")
    env = {**os.environ, "QT_SCALE_FACTOR": scale, "QT_QPA_PLATFORM": "offscreen", "LOCALAPPDATA": str(tmp_path)}
    result = subprocess.run(
        [sys.executable, "-c", _FRAME_DPI_PROBE, language, scale, str(tmp_path / "settings.ini"), str(pdf)],
        env=env, capture_output=True, text=True, timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.parametrize("language,expected", [("it", "File PDF locali da aprire"), ("en", "Local PDF files to open")])
def test_cli_help_uses_language_without_constructing_widgets(language, expected, tmp_path):
    local = tmp_path / "pdpdf"
    local.mkdir()
    (local / "settings.ini").write_text(f"[ui]\nlanguage={language}\n", encoding="utf-8")
    env = {**os.environ, "LOCALAPPDATA": str(tmp_path), "QT_QPA_PLATFORM": "not-a-real-platform"}
    result = subprocess.run([sys.executable, "-m", "pdf_annotator", "--help"], env=env,
                            capture_output=True, text=True, timeout=10)
    assert result.returncode == 0 and expected in result.stdout, result.stdout + result.stderr
