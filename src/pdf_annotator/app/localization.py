"""Resolve and install the UI language for one application run."""

from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
import re

from PySide6.QtCore import QCoreApplication, QDate, QLibraryInfo, QLocale, QTime, QTranslator


AUTO = "auto"
SOURCE_LANGUAGE = "en"
CATALOG_DIR = Path(__file__).resolve().parents[1] / "translations"
_LOCALE_PROPERTY = "pdpdfPresentationLocale"
_PDF_DATE = re.compile(
    r"(?:D:)?([0-9]{4})([0-9]{2})([0-9]{2})"
    r"(?:([0-9]{2})([0-9]{2})([0-9]{2})(Z|[+-][0-9]{2}'[0-9]{2}'?)?)?"
)


@dataclass(frozen=True, slots=True)
class Language:
    name: str
    locale_name: str


LANGUAGES = {
    "it": Language("Italiano", "it_IT"),
    "en": Language("English", "en_US"),
}


@dataclass(frozen=True, slots=True)
class UiLanguage:
    code: str
    locale: QLocale


def presentation_locale() -> QLocale:
    app = QCoreApplication.instance()
    locale = app.property(_LOCALE_PROPERTY) if app is not None else None
    return locale if isinstance(locale, QLocale) else QLocale(LANGUAGES[SOURCE_LANGUAGE].locale_name)


def number(value: int | float | Decimal) -> str:
    """Use regional separators without converting exact decimal quantities to float."""
    locale = presentation_locale()
    if isinstance(value, int) and -(2**63) <= value < 2**63:
        return locale.toString(value)
    if isinstance(value, float) and value.is_integer() and abs(value) < 2**63:
        return locale.toString(int(value))
    decimal = Decimal(str(value))
    if not decimal.is_finite():
        return str(value)
    whole, separator, fraction = format(decimal.copy_abs(), "f").partition(".")
    sign = locale.negativeSign() if decimal.is_signed() else ""
    integer = int(whole)
    displayed = locale.toString(integer) if integer < 2**63 else whole
    return sign + displayed + (locale.decimalPoint() + fraction if separator else "")


def pdf_date(value: str) -> str:
    match = _PDF_DATE.fullmatch(value)
    if match is None:
        return value
    date = QDate(*(int(part) for part in match.group(1, 2, 3)))
    if not date.isValid():
        return value
    locale = presentation_locale()
    short_format = QLocale.FormatType.ShortFormat
    date_format = re.sub(r"(?<!y)yy(?!y)", "yyyy", locale.dateFormat(short_format))
    display = locale.toString(date, date_format)
    if match[4] is None:
        return display
    time = QTime(*(int(part) for part in match.group(4, 5, 6)))
    zone = match[7] or ""
    if not time.isValid() or (zone not in ("", "Z") and (int(zone[1:3]) > 23 or int(zone[4:6]) > 59)):
        return value
    if zone and zone != "Z":
        zone = f"{zone[:3]}:{zone[4:6]}"
    time_format = locale.timeFormat(short_format)
    if "ss" not in time_format:
        time_format = time_format.replace("mm", "mm:ss")
    return " ".join(part for part in (display, locale.toString(time, time_format), zone) if part)


def resolve_ui_language(preference: str, system_languages: Sequence[str] | None = None) -> UiLanguage:
    if preference in LANGUAGES:
        return UiLanguage(preference, QLocale(LANGUAGES[preference].locale_name))
    if system_languages is None:
        system_languages = QLocale.system().uiLanguages()
    for tag in system_languages:
        tag = tag.replace("_", "-")
        code = tag.partition("-")[0].lower()
        if code in LANGUAGES:
            return UiLanguage(code, QLocale(tag))
    return UiLanguage(SOURCE_LANGUAGE, QLocale(LANGUAGES[SOURCE_LANGUAGE].locale_name))


def _load_catalog(path: Path) -> QTranslator | None:
    translator = QTranslator()
    if path.is_file() and translator.load(str(path)) and not translator.isEmpty():
        return translator
    return None


def _catalogs(preference: str, system_languages: Sequence[str] | None, app_catalogs: Path,
              qt_catalogs: Path | None) -> tuple[UiLanguage, QTranslator | None, QTranslator | None]:
    ui = resolve_ui_language(preference, system_languages)
    application = _load_catalog(app_catalogs / f"pdpdf_{ui.code}.qm")
    qt = None
    if ui.code != SOURCE_LANGUAGE:
        if qt_catalogs is None:
            qt_catalogs = Path(QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath))
        qt = _load_catalog(qt_catalogs / f"qtbase_{ui.code}.qm")
        if application is None or qt is None:
            # Keep the application and its Qt widgets in the same fallback language.
            ui = resolve_ui_language(SOURCE_LANGUAGE)
            application = _load_catalog(app_catalogs / f"pdpdf_{ui.code}.qm")
            qt = None
    return ui, qt, application


def command_line_catalog(preference: str) -> QTranslator | None:
    # CLI help can be requested before Qt has an application instance.
    return _catalogs(preference, None, CATALOG_DIR, None)[2]


@contextmanager
def install_localization(
    app: QCoreApplication, preference: str, *, system_languages: Sequence[str] | None = None,
    app_catalogs: Path = CATALOG_DIR, qt_catalogs: Path | None = None,
) -> Iterator[UiLanguage]:
    ui, qt, application = _catalogs(preference, system_languages, app_catalogs, qt_catalogs)
    installed = []
    previous_locale = app.property(_LOCALE_PROPERTY)
    app.setProperty(_LOCALE_PROPERTY, ui.locale)
    try:
        for translator in (qt, application):
            if translator is not None and app.installTranslator(translator):
                installed.append(translator)
        yield ui
    finally:
        for translator in reversed(installed):
            app.removeTranslator(translator)
        app.setProperty(_LOCALE_PROPERTY, previous_locale)
