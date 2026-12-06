"""M39.2 language settings and startup, with real catalogs and an offscreen Qt app."""

from functools import partial
from pathlib import Path
import runpy
from shutil import copyfile
import socket
import subprocess
import sys

import pytest
from PySide6.QtCore import QCoreApplication, QLibraryInfo, QLocale, QSettings
from PySide6.QtWidgets import QMessageBox

from pdf_annotator import main as entry_point
from pdf_annotator.app import branding, main_window
from pdf_annotator.app.localization import CATALOG_DIR, install_localization, number, resolve_ui_language
from pdf_annotator.app.main_window import MainWindow
from pdf_annotator.app.preferences import LANGUAGE_KEY, AppPreferences, settings_path
from tests.conftest import close_window_discard, wait_until
from tests.test_m6_viewer import _open
from tests.test_save_m15 import ink, submit


@pytest.mark.parametrize(("preference", "system", "expected"), [
    ("auto", ["it-Latn-IT", "en-US"], ("it", "it_IT")),
    ("auto", ["it-CH", "en-GB"], ("it", "it_CH")),
    ("auto", ["en-Latn-GB", "it-IT"], ("en", "en_GB")),
    ("auto", ["fr-FR", "en-AU", "it-IT"], ("en", "en_AU")),
    ("auto", ["de-DE", "it_CH"], ("it", "it_CH")),
    ("auto", ["fr-FR", "de-DE"], ("en", "en_US")),
    ("auto", [], ("en", "en_US")),
    ("it", ["en-GB"], ("it", "it_IT")),
    ("en", ["it-CH"], ("en", "en_US")),
])
def test_language_resolution(preference, system, expected):
    selected = resolve_ui_language(preference, system)
    assert (selected.code, selected.locale.name()) == expected


def test_automatic_reads_ordered_system_languages(monkeypatch):
    class SystemLocale:
        def uiLanguages(self):
            return ["de-DE", "it-CH", "en-GB"]

    monkeypatch.setattr(QLocale, "system", SystemLocale)
    assert resolve_ui_language("auto").locale.name() == "it_CH"


def test_preferences_use_user_ini_and_keep_other_values(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    expected = tmp_path / "pdpdf" / "settings.ini"
    assert settings_path() == expected
    preferences = AppPreferences()
    assert preferences.language == "auto"
    assert not expected.exists()
    settings = QSettings(str(expected), QSettings.Format.IniFormat)
    settings.setValue("future/example", "keep")
    settings.sync()
    assert preferences.save_language("it")
    assert AppPreferences().language == "it"
    settings.sync()
    assert settings.value("future/example") == "keep"
    assert settings.value(LANGUAGE_KEY) == "it"


@pytest.mark.parametrize("contents", [b"[ui]\nlanguage=fr\n", b"[ui]\nlanguage=en,it\n", b"[ui\nlanguage=it\n"])
def test_invalid_or_damaged_preferences_fall_back_and_can_be_replaced(tmp_path, contents):
    path = tmp_path / "settings.ini"
    path.write_bytes(contents)
    preferences = AppPreferences(path)
    assert preferences.language == "auto"
    assert preferences.save_language("en")
    assert AppPreferences(path).language == "en"


@pytest.mark.parametrize("language,menu,button,forms,qt_cancel", [
    ("en", "View", "Open PDF…", ["0 pages", "1 page", "2 pages", "10,001 pages"], "Cancel"),
    ("it", "Visualizza", "Apri PDF…", ["0 pagine", "1 pagina", "2 pagine", "10.001 pagine"], "Annulla"),
])
def test_real_catalogs_localize_widgets_and_use_native_plural_rules(
    app, tmp_path, language, menu, button, forms, qt_cancel,
):
    default_locale = QLocale().name()
    preferences = AppPreferences(tmp_path / "settings.ini")
    with install_localization(app, language) as selected:
        window = MainWindow(preferences=preferences, ui_language=selected)
        try:
            assert window.view_menu.title() == menu
            assert window.welcome.open_button.text() == button
            assert [window.tr("Pages: {count}", None, count).format(count=number(count))
                    for count in (0, 1, 2, 10001)] == forms
            assert QCoreApplication.translate("QPlatformTheme", "Cancel") == qt_cancel
            label = window.language_menu.actions()[-1].text()
            assert label == ("Current language: English" if language == "en" else "Lingua in uso: Italiano")
            assert QLocale().name() == default_locale
        finally:
            close_window_discard(window)
    assert QCoreApplication.translate("MainWindow", "View") == "View"
    assert QCoreApplication.translate("QPlatformTheme", "Cancel") == "Cancel"


@pytest.mark.parametrize(("resource", "damaged"), [("app", False), ("app", True), ("qt", False), ("qt", True)])
def test_missing_or_damaged_italian_catalog_falls_back_to_english(app, tmp_path, resource, damaged):
    qt_source = Path(QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath))
    app_catalogs = tmp_path / "app"
    app_catalogs.mkdir()
    copyfile(CATALOG_DIR / "pdpdf_en.qm", app_catalogs / "pdpdf_en.qm")
    if resource == "app":
        if damaged:
            (app_catalogs / "pdpdf_it.qm").write_bytes(b"not a translation catalog")
        qt_catalogs = qt_source
    else:
        copyfile(CATALOG_DIR / "pdpdf_it.qm", app_catalogs / "pdpdf_it.qm")
        qt_catalogs = tmp_path / "qt"
        qt_catalogs.mkdir()
        if damaged:
            (qt_catalogs / "qtbase_it.qm").write_bytes(b"not a translation catalog")
    with install_localization(app, "it", app_catalogs=app_catalogs, qt_catalogs=qt_catalogs) as selected:
        assert (selected.code, selected.locale.name()) == ("en", "en_US")
        assert QCoreApplication.translate("MainWindow", "Pages: {count}", None, 1).format(count=1) == "1 page"
        assert QCoreApplication.translate("QPlatformTheme", "Cancel") == "Cancel"


@pytest.mark.parametrize("fallback", [False, True])
def test_startup_works_without_network_including_without_catalogs(app, tmp_path, monkeypatch, fallback):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    def offline(*_args, **_kwargs):
        pytest.fail("Application startup attempted a network connection")

    monkeypatch.setattr(socket.socket, "connect", offline)
    monkeypatch.setattr(socket.socket, "connect_ex", offline)
    assert AppPreferences().save_language("it")
    if fallback:
        monkeypatch.setattr("pdf_annotator.app.localization.install_localization",
                            partial(install_localization, app_catalogs=tmp_path / "no-catalogs"))
    windows = []

    def create_window(**kwargs):
        window = MainWindow(**kwargs)
        windows.append(window)
        return window

    monkeypatch.setattr(main_window, "MainWindow", create_window)
    monkeypatch.setattr(app, "exec", lambda: 0)
    try:
        assert entry_point.main([]) == 0
        window, = windows
        assert window.language_menu.title() == ("Language" if fallback else "Lingua")
        choices = [action for action in window.language_menu.actions() if action.isCheckable()]
        assert [action.text() for action in choices] == ["Automatic" if fallback else "Automatico", "Italiano", "English"]
        assert [action.data() for action in choices if action.isChecked()] == ["it"]
        assert window.language_menu.actions()[-1].text() == (
            "Current language: English" if fallback else "Lingua in uso: Italiano")
    finally:
        for window in windows:
            close_window_discard(window)


def test_translator_installed_before_bootstrap_error(app, tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    assert AppPreferences().save_language("it")
    monkeypatch.setattr(branding, "WINDOW_ICON_PATH", tmp_path / "missing.ico")
    shown = []
    monkeypatch.setattr(QMessageBox, "critical", lambda _parent, title, text: shown.append((title, text)))
    assert entry_point.main([]) == 2
    assert shown == [("pdpdf", "L'icona dell'applicazione non è disponibile.")]


def test_failed_settings_write_restores_the_configured_menu_choice(localized_window_options, tmp_path):
    parent = tmp_path / "blocked"
    parent.write_text("regular file", encoding="utf-8")
    preferences = AppPreferences(parent / "settings.ini")
    window = MainWindow(preferences=preferences, ui_language=localized_window_options["ui_language"])
    try:
        window._language_actions["it"].trigger()
        assert window._language_actions["auto"].isChecked()
        assert not window._language_actions["it"].isChecked()
        assert preferences.language == "auto" and window.ui_language.code == "en"
        assert window.statusBar().currentMessage() == "Could not save the language preference."
        assert parent.read_text(encoding="utf-8") == "regular file"
    finally:
        close_window_discard(window)


def test_language_change_preserves_open_sessions_until_ordinary_exit(app, tmp_path, pdf_fixture_copy, monkeypatch):
    settings = tmp_path / "settings.ini"
    preferences = AppPreferences(settings)
    assert preferences.save_language("it")
    with install_localization(app, preferences.language) as initial_language:
        window = MainWindow(preferences=preferences, ui_language=initial_language)
        window.show()
        try:
            first, view = _open(window, pdf_fixture_copy(tmp_path / "first.pdf"))
            second, _ = _open(window, pdf_fixture_copy(tmp_path / "second.pdf"))
            submit(window.manager, ink(first))
            window.manager.activate(first.document_id)
            window._open_find_bar()
            window.search_field.setText("Prima")
            workers = (first.worker, second.worker)
            revision = first.document_revision
            monkeypatch.setattr(window.reviews, "busy", lambda document_id: document_id == first.document_id)
            close_confirmations = []

            def cancel_review_close(session):
                close_confirmations.append(session.document_id)
                return False

            monkeypatch.setattr(window, "_confirm_review_close", cancel_review_close)
            window._language_actions["en"].trigger()
            assert window._language_actions["en"].isChecked()
            assert window.statusBar().currentMessage() == "La preferenza di lingua si applicherà al prossimo avvio di pdpdf."
            assert window.view_menu.title() == "Visualizza"
            assert window.language_menu.actions()[-1].text() == "Lingua in uso: Italiano"
            assert window.ui_language is initial_language
            assert not close_confirmations
            assert window.tabs.count() == 2 and window.tabs.currentWidget() is view
            assert (first.worker, second.worker) == workers and first.document_revision == revision and first.dirty
            assert first.ui.search.query == window.search_field.text() == "Prima"
            window.close()
            assert close_confirmations == [first.document_id]
            assert window.tabs.count() == 2 and first.dirty

            monkeypatch.setattr(window.reviews, "busy", lambda _document_id: False)
            assert window._save_document(first.document_id) and first.saving
            window._language_actions["auto"].trigger()
            window._language_actions["en"].trigger()
            assert first.saving and first.worker is workers[0]
            wait_until(lambda: not first.saving and not first.dirty)
            window.close()
            wait_until(lambda: window.manager.is_shutdown and window.reviews.is_shutdown)
        finally:
            if not window.manager.is_shutdown:
                close_window_discard(window)

    reread = AppPreferences(settings)
    assert reread.language == "en"
    with install_localization(app, reread.language, system_languages=["it-IT"]) as next_language:
        restarted = MainWindow(preferences=reread, ui_language=next_language)
        try:
            assert restarted.view_menu.title() == "View" and restarted.tabs.count() == 0
            assert restarted._language_actions["en"].isChecked()
        finally:
            close_window_discard(restarted)


def test_linguist_check_reextracts_and_recompiles_both_catalogs(tmp_path):
    script = Path(__file__).resolve().parents[1] / "packaging" / "translations.py"
    completed = subprocess.run([sys.executable, script, "check"], cwd=tmp_path,
                               capture_output=True, text=True, timeout=30)
    assert completed.returncode == 0, completed.stdout + completed.stderr


@pytest.mark.parametrize("before,after,error", [
    ("<translation>Lingua</translation>", '<translation type="unfinished">Lingua</translation>', "Unfinished"),
    ("Lingua in uso: {language}", "Lingua in uso: {name}", "changed placeholders"),
    ("Lingua in uso: {language}", "Lingua in uso: {language:d}", "plain named format argument"),
    ("<numerusform>{count} pagine</numerusform>", "", "Wrong number of plural forms"),
    ("<translation>Lingua</translation>", "<translation>&lt;b&gt;Lingua&lt;/b&gt;</translation>", "Changed markup"),
])
def test_catalog_validation_rejects_bad_translations(tmp_path, monkeypatch, before, after, error):
    root = Path(__file__).resolve().parents[1]
    monkeypatch.syspath_prepend(str(root / "src"))
    validate = runpy.run_path(str(root / "packaging" / "translations.py"))["validate"]
    source = (CATALOG_DIR / "pdpdf_it.ts").read_text(encoding="utf-8")
    assert before in source
    damaged = tmp_path / "pdpdf_it.ts"
    damaged.write_text(source.replace(before, after), encoding="utf-8")
    with pytest.raises(ValueError, match=error):
        validate(damaged, "it")
