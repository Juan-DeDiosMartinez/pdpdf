"""Update, compile and verify pdpdf's Qt translation catalogs from the source tree."""

import argparse
from collections import Counter
from html.parser import HTMLParser
import os
from pathlib import Path
from string import Formatter
import subprocess
import sys
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from pdf_annotator.app.localization import CATALOG_DIR, LANGUAGES, SOURCE_LANGUAGE


PLURAL_FORMS = {"en": 2, "it": 2}


def linguist(tool: str, *args: str | Path) -> None:
    suffix = ".exe" if os.name == "nt" else ""
    program = Path(sys.executable).with_name(f"pyside6-{tool}{suffix}")
    subprocess.run([program, *args], cwd=ROOT, check=True)


def update(catalog: Path, language: str) -> None:
    sources = sorted(path.relative_to(ROOT) for path in (ROOT / "src/pdf_annotator").rglob("*.py")
                     if "spikes" not in path.relative_to(ROOT).parts)
    mode = ["-pluralonly"] if language == SOURCE_LANGUAGE else []
    linguist("lupdate", "-locations", "none", "-sort-messages", "-no-obsolete", "-warnings-are-errors",
             "-disable-heuristic", "sametext", "-disable-heuristic", "similartext",
             "-source-language", SOURCE_LANGUAGE, "-target-language", language,
             *mode, *sources, "-ts", catalog)


def placeholders(text: str) -> Counter[str]:
    fields = Counter()
    for _, name, format_spec, conversion in Formatter().parse(text):
        if name is not None:
            if not name.isidentifier() or format_spec or conversion is not None:
                raise ValueError(f"Expected a plain named format argument: {name!r}")
            fields[name] += 1
    if numerus := text.count("%n"):
        fields["%n"] = numerus
    return fields


def markup(text: str) -> list[tuple]:
    class Tags(HTMLParser):
        def __init__(self) -> None:
            super().__init__()
            self.events = []

        def handle_starttag(self, tag, attrs) -> None:
            self.events.append(("start", tag, sorted(attrs)))

        def handle_endtag(self, tag) -> None:
            self.events.append(("end", tag))

    parser = Tags()
    parser.feed(text)
    parser.close()
    return parser.events


def validate(catalog: Path, language: str) -> None:
    tree = ET.parse(catalog).getroot()
    if tree.get("language") != language or tree.get("sourcelanguage") != SOURCE_LANGUAGE:
        raise ValueError(f"Incorrect catalog languages in {catalog.name}")
    messages = tree.findall("./context/message")
    if not messages:
        raise ValueError(f"Empty catalog: {catalog.name}")
    for message in messages:
        source = message.findtext("source", "")
        translation = message.find("translation")
        label = f"{catalog.name}: {source!r}"
        if translation is None or translation.get("type") is not None:
            raise ValueError(f"Unfinished or inactive translation in {label}")
        plural = message.get("numerus") == "yes"
        fields = placeholders(source)
        if ((plural and not ({"%n", "count"} & fields.keys())) or (not plural and "%n" in fields)
                or (language == SOURCE_LANGUAGE and not plural)):
            raise ValueError(f"Unexpected numerus in {label}")
        forms = [form.text or "" for form in translation.findall("numerusform")]
        if plural:
            if len(forms) != PLURAL_FORMS[language]:
                raise ValueError(f"Wrong number of plural forms in {label}")
        else:
            if forms:
                raise ValueError(f"Unexpected plural forms in {label}")
            forms = [translation.text or ""]
        for form in forms:
            if not form.strip() or placeholders(form) != fields:
                raise ValueError(f"Empty translation or changed placeholders in {label}")
            if markup(form) != markup(source):
                raise ValueError(f"Changed markup in {label}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("update", "compile", "check"))
    command = parser.parse_args(argv).command
    try:
        if command == "update":
            CATALOG_DIR.mkdir(exist_ok=True)
        with TemporaryDirectory() as work:
            outputs = []
            for language in sorted(LANGUAGES):
                catalog = CATALOG_DIR / f"pdpdf_{language}.ts"
                if command == "update":
                    update(catalog, language)
                    continue
                if command == "check":
                    scratch = Path(work) / catalog.name
                    scratch.write_bytes(catalog.read_bytes())
                    update(scratch, language)
                    if scratch.read_text(encoding="utf-8") != catalog.read_text(encoding="utf-8"):
                        raise ValueError(f"Catalog out of date: {catalog.name}. Run update first.")
                validate(catalog, language)
                target = catalog.with_suffix(".qm")
                compiled = Path(work) / target.name
                linguist("lrelease", "-fail-on-unfinished", "-fail-on-invalid", catalog, "-qm", compiled)
                contents = compiled.read_bytes()
                if command == "check" and contents != target.read_bytes():
                    raise ValueError(f"Compiled catalog out of date: {target.name}. Run compile first.")
                outputs.append((target, contents))
            if command == "compile":
                for target, contents in outputs:
                    target.write_bytes(contents)
    except (OSError, ValueError, ET.ParseError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
