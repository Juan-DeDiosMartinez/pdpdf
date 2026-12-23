"""Reproducible PDFs and read-only inspection in a separate test process."""

from base64 import b64decode
import json
from pathlib import Path
import random
import subprocess
import sys

from pdf_annotator.worker.review_snapshot import write_snapshot


def run_fixture(*args: str | int | Path) -> bytes:
    result = subprocess.run([sys.executable, "-m", "tests.m21_review_fixtures", *map(str, args)],
                            capture_output=True, timeout=30)
    assert result.returncode == 0, result.stderr.decode("utf-8", errors="replace")
    return result.stdout


def make_pdf(path: Path, pages: int, image_side: int = 0, *, annotated: bool = False) -> None:
    import pymupdf

    rng = random.Random(212)
    with pymupdf.open() as doc:
        for index in range(pages):
            page = doc.new_page(width=420, height=560)
            page.insert_text((40, 85), f"Pagina fisica {index:04d} — fixture M21.2")
            if image_side:
                samples = rng.randbytes(image_side * image_side * 3)
                pix = pymupdf.Pixmap(pymupdf.csRGB, image_side, image_side, samples, False)
                page.insert_image(pymupdf.Rect(40, 130, 380, 470), pixmap=pix)
            if annotated and index == 0:
                root = page.add_text_annot((100, 100), "Nota originaria")
                root.set_popup(pymupdf.Rect(180, 100, 350, 185))
                reply = page.add_text_annot((135, 120), "Risposta originaria")
                reply.set_irt_xref(root.xref)
                doc.xref_set_key(reply.xref, "RT", "/R")
                page.set_cropbox(pymupdf.Rect(15, 35, 395, 520))
                page.set_rotation(90)
            if annotated and index == 2:
                page.add_text_annot((100, 100), "Nota da cancellare")
        if annotated:
            doc.embfile_add("fixture.txt", b"snapshot-only attachment")
            doc.xref_set_key(doc.pdf_catalog(), "PageMode", "/UseOutlines")
            write_snapshot(doc, path)
        else:
            doc.save(path)


def pdf_state(path: Path) -> dict:
    import pymupdf

    with pymupdf.open(path) as doc:
        pages = []
        for page in doc:
            records = []
            for xref, _kind, _name in page.annot_xrefs():
                keys = {key: doc.xref_get_key(xref, key)[1] for key in
                        ("Subtype", "Contents", "NM", "IRT", "RT", "Popup", "Rect")}
                records.append({"xref": xref, **keys})
            pages.append({"text": page.get_text(), "cropbox": list(page.cropbox),
                          "rotation": page.rotation, "annotations": records})
        return {"pages": pages, "mode": doc.xref_get_key(doc.pdf_catalog(), "PageMode")[1],
                "attachments": doc.embfile_names()}


def proposal(text: str | None = None, *, operation: str = "replace", page: int = 0,
             side: str | None = None) -> dict:
    return {
        "operation": operation, "original_text": text if operation != "insert" else None,
        "context_before": None, "context_after": None, "page_index": page,
        "insert_anchor": {"text": text, "side": side} if operation == "insert" else None,
        "replacement_text": "è " if operation in ("replace", "insert") else None,
        "reason": "Motivazione della fixture.", "category": "grammar",
    }


def make_insert_example_pdf(path: Path) -> None:
    import pymupdf

    with pymupdf.open() as pdf:
        page = pdf.new_page()
        for y, line in (
            (60, "Leggi il testo prima parte)."),
            (90, "Ripassa la prima lezione."),
            (120, "Per favore, Luca apri il quaderno."),
            (150, "Arriva Luca in aula."),
        ):
            page.insert_text((40, y), line)
        pdf.save(path)


def make_application_pdf(path: Path, *, changed: bool = False) -> None:
    import pymupdf

    with pymupdf.open() as pdf:
        page = pdf.new_page(width=360, height=430)
        page.insert_text((40, 85), "Frase da\nmodificare adesso.")
        page.insert_text((40, 150), "Elimina questa parola." if not changed else "Tieni questo periodo.")
        page.insert_text((40, 180), "Conserva Ambigua Ambigua.")
        page.insert_text((40, 205), "    return 0;", fontname="cour")
        page.add_text_annot((40, 310), "Nota estranea")
        page.add_freetext_annot(pymupdf.Rect(40, 340, 180, 370), "Frase da modificare")
        page = pdf.new_page(width=320, height=440)
        page.insert_text((185, 130), "Annota qui.")
        page.set_cropbox(pymupdf.Rect(20, 40, 300, 410))
        page.set_rotation(90)
        for index in range(2, 6):
            page = pdf.new_page(width=360, height=430)
            page.insert_text((40, 100), f"Correzione per pagina {index}.")
        pdf.save(path)


LANGUAGE_PASSAGES = (
    ("Questo libro e interessante.", "Questo libro è interessante."),
    ("This chapter are short.", "This chapter is short."),
    ("La guida says to click Savee.", "La guida says to click Save."),
)


def make_language_pdf(path: Path) -> None:
    import pymupdf

    with pymupdf.open() as pdf:
        page = pdf.new_page(width=400, height=500)
        for index, (original, _) in enumerate(LANGUAGE_PASSAGES):
            page.insert_text((40, 85 + 55 * index), original)
        note = page.add_text_annot((40, 360), "Già presente. Non riscrivere.")
        note.set_info(title="Revisione IA", subject="Nota di revisione")
        pdf.embfile_add("private-fixture.txt", b"unrelated attachment")
        pdf.save(path)


def make_multimodal_pdf(path: Path) -> None:
    import pymupdf

    def centered_lines(page, first, second, *, separate_boxes=False):
        if separate_boxes:
            page.draw_rect(pymupdf.Rect(50, 86, 250, 102), fill=(.9, .9, .9))
            page.draw_rect(pymupdf.Rect(50, 103, 250, 119), fill=(.8, .8, .8))
        for text, baseline in ((first + " ", 100), (second, 113)):
            width = pymupdf.get_text_length(text.rstrip(), fontsize=10)
            page.insert_text((150 - width / 2, baseline), text, fontsize=10)

    with pymupdf.open() as pdf:
        page = pdf.new_page(width=320, height=380)
        centered_lines(page, "The centered opening runs longer", "ending here.")
        page.add_rect_annot(pymupdf.Rect(50, 86, 250, 102))
        page.set_cropbox(pymupdf.Rect(15, 20, 305, 360))
        page.set_rotation(90)
        page = pdf.new_page(width=320, height=380)
        page.insert_text((40, 100), "A ofXne only", fontsize=10)
        page.insert_text((40, 116), "B then ofXne after", fontsize=10)
        font = page.get_fonts()[0][0]
        cmap = pdf.get_new_xref()
        pdf.update_object(cmap, "<<>>")
        # One character code with a two-character Unicode mapping in the PDF.
        pdf.update_stream(cmap, b"begincmap 1 begincodespacerange <00> <ff> endcodespacerange "
                          b"1 beginbfchar <58> <00660069> endbfchar endcmap")
        pdf.xref_set_key(font, "ToUnicode", f"{cmap} 0 R")
        page = pdf.new_page(width=320, height=380)
        centered_lines(page, "Graphic region one is very wide", "graphic region two", separate_boxes=True)
        page.insert_text((40, 170), "A short label", fontsize=10)
        page.insert_text((185, 183), "different column.", fontsize=10)
        pdf.save(path)


def verify_repeated_label_context() -> None:
    from dataclasses import replace

    import pymupdf

    from pdf_annotator.domain.geometry import PageBounds
    from pdf_annotator.domain.identifiers import new_command_id
    from pdf_annotator.worker.review_localization import localize_item
    from pdf_annotator.worker.review_localization_text import PageMatcher, build_run

    def line(text, y, x=40):
        chars = [{"c": char, "origin": (x + 5 * i, y),
                  "bbox": (x + 5 * i, y - 8, x + 5 * i + 5, y + 2)}
                 for i, char in enumerate(text)]
        return {"dir": (1.0, 0.0), "wmode": 0,
                "spans": [{"chars": chars, "flags": 0, "size": 10, "ascender": .8, "descender": -.2,
                           "bbox": (x, y - 8, x + 5 * len(text), y + 2)}]}

    bounds = PageBounds(300, 300)
    first = build_run([(0, line("A\t offine", 100)), (0, line("B\t", 113))], bounds)
    item = proposal("offine")
    item.update(context_before="A", context_after="B then offine after")
    for block, baseline, expected in ((0, 113, "text_exact"), (0, 114, "ambiguous"), (1, 113, "ambiguous")):
        second = build_run([(block, line("B\t then offine after", baseline))], bounds)
        matcher = PageMatcher((first, second), bounds)
        result = localize_item(0, item, matcher, new_command_id())
        assert result.status == expected and result.candidate_count == 2
        if expected == "text_exact":
            assert result.context_match_count == 1 and result.quads[0][0][1] < 100

    item.update(context_before="Domanda: A", context_after="qui")
    question = build_run([(0, line("Domanda:", 100)), (0, line("A\t", 113))], bounds)
    alternative = build_run([(0, line("B\t offine qui", 126))], bounds)
    answer = build_run([(0, line("A\t offine qui", 113))], bounds)
    expected = PageMatcher((answer, alternative), bounds)
    state, matches = expected.candidates("offine")
    assert state == "text_exact"
    expected_quads = expected.geometry(matches[0], new_command_id(), collapsed_whitespace=False)[1]
    matcher = PageMatcher((question, answer, alternative), bounds)
    result = localize_item(0, item, matcher, new_command_id())
    assert (result.status, result.candidate_count, result.context_match_count) == ("text_exact", 2, 1)
    assert result.source_range == {"run_index": 1, "start": 3, "end_exclusive": 9}
    assert matcher.geometry(matcher.candidates("offine")[1][0], new_command_id(),
                            collapsed_whitespace=False)[1] == expected_quads

    different_tab = build_run([(0, line("A\t offine qui", 113, 41))], bounds)
    different_tab = replace(answer, glyphs=(answer.glyphs[0], different_tab.glyphs[1], *answer.glyphs[2:]))
    detached_line = line("A\t", 113)
    detached_line["spans"].extend(line(" offine qui", 113, 160)["spans"])
    detached_answer = build_run([(0, detached_line)], bounds)
    failures = {
        "tab shifted": ((question, different_tab, alternative), [], "qui"),
        "different block": ((question, build_run([(1, line("A\t offine qui", 113))], bounds), alternative), [], "qui"),
        "different orientation": ((question, replace(answer, lines=(replace(answer.lines[0], direction=(0., 1.)),)),
                                    alternative), [], "qui"),
        "different column": ((build_run([(0, line("Domanda:", 100, 160)), (0, line("A\t", 113))], bounds),
                              answer, alternative), [], "qui"),
        "detached answer column": ((question, detached_answer, alternative), [], "qui"),
        "different boxes": ((question, answer, alternative), [pymupdf.Rect(35, 85, 100, 106)], "qui"),
        "horizontal graphic barrier": ((question, answer, alternative), [pymupdf.Rect(35, 103, 100, 105)], "qui"),
        "vertical graphic barrier": ((question, answer, alternative), [pymupdf.Rect(49, 103, 51, 120)], "qui"),
        "different marker": ((question, build_run([(0, line("C\t offine qui", 113))], bounds), alternative), [], "qui"),
        "duplicate marker-only runs": ((question, build_run([(0, line("A\t", 113))], bounds),
                                       answer, alternative), [], "qui"),
        "contradictory context": ((question, answer, alternative), [], "altrove"),
    }
    for label, (runs, graphics, after) in failures.items():
        result = localize_item(0, {**item, "context_after": after},
                               PageMatcher(runs, bounds, graphics=lambda: graphics), new_command_id())
        assert (result.status, result.candidate_count, result.context_match_count) == ("ambiguous", 2, 0), label

    repeated_question = build_run([(0, line("Domanda:", 150)), (0, line("A\t", 163))], bounds)
    repeated_answer = build_run([(0, line("A\t offine qui", 163))], bounds)
    matcher = PageMatcher((question, answer, repeated_question, repeated_answer), bounds)
    result = localize_item(0, item, matcher, new_command_id())
    assert (result.status, result.candidate_count, result.context_match_count, result.reason) == (
        "ambiguous", 2, 2, "context_not_unique")


def raw_review_line(y: int, *pieces: tuple[str, str], x: int = 40) -> dict:
    x0 = x
    spans = []
    for font, text in pieces:
        chars = []
        for char in text:
            width = 6 if font == "Code" else (4 if char in " i." else 7)
            chars.append({"c": char, "origin": (x, y), "bbox": (x, y - 8, x + width, y + 2)})
            x += width
        spans.append({"font": font, "chars": chars, "flags": 0, "size": 10, "color": 0,
                      "ascender": .8, "descender": -.2,
                      "bbox": (chars[0]["origin"][0], y - 8, x, y + 2)})
    return {"dir": (1., 0.), "wmode": 0, "bbox": (x0, y - 8, x, y + 2), "spans": spans}


def verify_context_recovery() -> None:
    import pymupdf

    from pdf_annotator.domain.geometry import PageBounds
    from pdf_annotator.domain.identifiers import new_command_id
    from pdf_annotator.worker.review_localization import localize_item
    from pdf_annotator.worker.review_localization_text import PageMatcher, build_run

    bounds = PageBounds(800, 400)

    def run(*lines, block=0, x=40, leading=13):
        return build_run([(block if i else 0, raw_review_line(
            100 + i * leading, ("Prose", text), x=x if i else 40))
            for i, text in enumerate(lines)], bounds)

    def check(*runs, query="dato", before="pagina", after="corretta", graphics=(), op="replace"):
        item = proposal(query, operation=op, side="after" if op == "insert" else None)
        item.update(context_before=before, context_after=after)
        return localize_item(0, item, PageMatcher(runs, bounds, graphics=lambda: graphics), new_command_id())

    other = run("altro dato diverso")
    for parts in (("pagi-", "na dato corretta"), ("pagina dato cor-", "retta"),
                  ("pagi\u00ad", "na dato corretta"),
                  ("pagi-", "na dato cor-", "retta")):
        target = run(*parts)
        hit = check(other, target, op="delete")
        reference = check(target, op="delete")
        assert hit.applicable and hit.matched_text == "dato" and hit.context_match_count == 1
        assert hit.source_range == {**reference.source_range, "run_index": 1}
        assert hit.quads == reference.quads
        assert not check(other, target, after="diversa").applicable
        assert not check(other, target, before="altra").applicable
        assert check(target, target).context_match_count == 2
        assert not check(other, target, op="comment").applicable

    first = run("pagi-", "na dato corretta")
    assert not check(other, first, before="pagina dato", op="insert").applicable
    assert not check(other, first, after=None).applicable
    assert not check(other, first, graphics=[pymupdf.Rect(20, 102, 300, 103)]).applicable
    for bad in (run("pagi-na dato corretta"), run("pagi-", "Na dato corretta"),
                run("pagi-", "na dato corretta", leading=25),
                run("pagi-", "na dato corretta", block=1), run("pagi-", "na dato corretta", x=300),
                run("pagi-", "na dato corretta", x=55), run("pagi-", "na \ufffd dato corretta")):
        assert not check(other, bad).applicable
    assert not check(other, run("alto-", "piano dato corretta"), run("Alto-piano"),
                     before="altopiano").applicable
    assert check(other, run("alto-piano pagi-", "na dato corretta"), before="alto-piano pagina").applicable

    exact = run("altro dato unico diverso")
    wrapped = run("pagina dato  ", "unico corretta")
    hyphen = run("pagina dato uni-", "co corretta")
    good = run("pagina dato unico corretta")
    for target in (wrapped, hyphen):
        hit = check(exact, exact, target, query="dato unico")
        assert (hit.status, hit.candidate_count, hit.context_match_count) == ("text_normalized", 3, 1)
        assert hit.source_range["run_index"] == 2 and len(hit.quads) == 2
        assert hit.matched_text == target.text[7:-9]
        # Live confirmation selects the full first line including layout spaces.
        last = target.glyphs[target.lines[0].end - 1]
        assert hit.quads[0][1][0] == last.quad.upper_right.x
        assert not check(exact, exact, target, query="dato unico", before="altra").applicable
        assert not check(exact, exact, target, query="dato unico", after=None).applicable
        preferred = check(good, exact, target, query="dato unico")
        assert preferred.status == "text_exact" and preferred.source_range["run_index"] == 0
    multiple = check(exact, exact, wrapped, hyphen, query="dato unico")
    assert multiple.status == "ambiguous" and multiple.context_match_count == 2
    assert not check(good, good, wrapped, query="dato unico").applicable
    ligature = check(run("altro filo diverso"), run("secondo filo diverso"),
                     run("pagina ﬁlo corretta"), query="filo")
    assert ligature.status == "text_normalized" and ligature.matched_text == "ﬁlo"


def verify_code_wrap() -> None:
    import pymupdf

    from pdf_annotator.domain.geometry import PageBounds
    from pdf_annotator.domain.identifiers import new_command_id
    from pdf_annotator.worker.review_localization import localize_item
    from pdf_annotator.worker.review_localization_text import PageMatcher, build_run

    bounds = PageBounds(1800, 400)
    query = 'device.refresh("now")'
    item = proposal(query)
    item.update(context_before="Usiamo", context_after=", poi")

    line = raw_review_line

    def result(runs, graphics=(), **fields):
        return localize_item(0, {**item, **fields}, PageMatcher(runs, bounds, graphics=lambda: graphics),
                             new_command_id())

    left = line(100, ("Prose", "Usiamo "), ("Code", "device."))
    right = line(113, ("Code", "refresh"), ("Prose", '("now"), poi'))
    run = build_run([(0, left), (0, right)], bounds)
    hit = result((run,))
    assert (hit.status, hit.candidate_count, hit.context_match_count) == ("text_normalized", 1, 1)
    assert hit.matched_text == 'device.\nrefresh("now")'
    assert hit.source_range == {"run_index": 0, "start": 7, "end_exclusive": 29}
    assert len(hit.quads) == 2 and hit.quads[0][0][0] > hit.quads[1][0][0]
    assert hit.quads[0][0][1] == 92 and hit.quads[1][0][1] == 105

    standalone = build_run([(0, line(140, ("Code", "module."))),
                            (0, line(153, ("Code", "compute(), then")))], bounds)
    hit = result((standalone,), original_text="module.compute()", context_before=None, context_after=", then")
    assert hit.applicable and hit.context_match_count == 1 and len(hit.quads) == 2

    corrupt = line(113, ("Code", "refresh"), ("Prose", '("now"), poi'))
    glyph = corrupt["spans"][1]["chars"][2]
    x0, y0, _, y1 = glyph["bbox"]
    glyph["bbox"] = (x0, y0, x0, y1)
    detached = line(113, ("Code", "refresh"))
    detached["spans"].extend(line(113, ("Prose", '("now"), poi'), x=145)["spans"])
    negative = {
        "autonomous instructions": (line(100, ("Code", "device();")), right, 0, ()),
        "native trailing space": (line(100, ("Prose", "Usiamo "), ("Code", "device. ")), right, 0, ()),
        "native indentation": (left, line(113, ("Code", '    refresh("now"), poi')), 0, ()),
        "geometric indentation": (left, line(113, ("Code", "refresh"), ("Prose", '("now"), poi'), x=55), 0, ()),
        "unclosed string": (line(100, ("Prose", 'Usiamo " '), ("Code", "device.")), right, 0, ()),
        "typographic quote": (line(100, ("Prose", "Usiamo “ "), ("Code", "device.")), right, 0, ()),
        "comment": (line(100, ("Prose", "// Usiamo "), ("Code", "device.")), right, 0, ()),
        "open block comment": (line(100, ("Prose", "/* Usiamo "), ("Code", "device.")), right, 0, ()),
        "paragraph separation": (left, line(117, ("Code", "refresh"), ("Prose", '("now"), poi')), 0, ()),
        "column": (left, line(113, ("Code", "refresh"), ("Prose", '("now"), poi'), x=250), 0, ()),
        "detached span": (left, detached, 0, ()),
        "separate block": (left, right, 1, ()),
        "table row": (left, right, 0, (pymupdf.Rect(20, 102, 300, 103),)),
        "different boxes": (left, right, 0, (pymupdf.Rect(20, 85, 200, 104),)),
        "proportional prose": (line(100, ("Prose", "device.")),
                               line(113, ("Prose", 'refresh("now"), poi')), 0, ()),
        "no call": (left, line(113, ("Code", "refresh"), ("Prose", ", poi")), 0, ()),
        "insufficient glyph geometry": (left, corrupt, 0, ()),
    }
    for label, (first, second, block, graphics) in negative.items():
        bad = build_run([(0, first), (block, second)], bounds)
        hit = result((bad,), graphics, context_before=None)
        assert not hit.applicable and hit.candidate_count == 0, label
    for fields in ({"context_before": "Altro"}, {"context_after": ", altrove"}):
        hit = result((run,), **fields)
        assert not hit.applicable and hit.candidate_count == 1 and hit.context_match_count == 0
    assert result((run,), context_before=None, context_after=None).candidate_count == 0

    second = build_run([(1, line(170, ("Prose", "Usiamo "), ("Code", "device."))),
                        (1, line(183, ("Code", "refresh"), ("Prose", '("now"), poi')))], bounds)
    hit = result((run, second))
    assert (hit.status, hit.candidate_count, hit.context_match_count) == ("ambiguous", 2, 2)
    assert result((run,) * 65).candidate_count == 0

    exact = build_run([(1, line(190, ("Code", query)))], bounds)
    hit = result((run, exact), context_before="incompatibile")
    assert hit.status == "text_exact" and hit.source_range["run_index"] == 1
    wrapped = build_run([(0, left), (0, line(113, ("Code", "refresh"), ("Prose", '("fi"), poi')))], bounds)
    ligature = build_run([(1, line(190, ("Code", 'device.refresh("ﬁ")')))], bounds)
    hit = result((wrapped, ligature), original_text='device.refresh("fi")', context_before="incompatibile")
    assert hit.status == "text_normalized" and hit.candidate_count == 1
    assert hit.source_range["run_index"] == 1


def application_pdf_state(path: Path) -> dict:
    import pymupdf

    with pymupdf.open(path) as doc:
        content, annotations, ai_reply_targets = [], [], []
        keys = ("Subtype", "T", "Subj", "Contents", "IRT", "RT", "IT", "QuadPoints", "Popup")
        for page in doc:
            content.append(page.read_contents().hex())
            refs = page.annot_xrefs()
            records = {xref: {key: doc.xref_get_key(xref, key)[1] for key in keys}
                       for xref, _, _ in refs}
            roots = {f"{xref} 0 R": name for xref, _, name in refs if name}
            annotations.append({name: records[xref] for xref, _, name in refs if name})
            ai_reply_targets.append([roots[record["IRT"]] for record in records.values()
                                     if record["RT"] == "/R" and record["T"] in ("Revisione IA", "pdpdf AI")
                                     and record["IRT"] in roots])
        return {"content": content, "annotations": annotations, "ai_reply_targets": ai_reply_targets}


def verify_application_evidence(workspace: Path) -> None:
    from uuid import uuid4

    import pymupdf
    import pytest

    from pdf_annotator.util.paths import identify_file
    from pdf_annotator.worker.review_application import ReviewApplicationWorker
    from pdf_annotator.worker.review_snapshot import ReviewError, ReviewSnapshotStore
    from pdf_annotator.worker.text_service import WorkerTextService

    source, target = workspace / "original.pdf", workspace / "changed.pdf"
    make_application_pdf(source)
    make_application_pdf(target, changed=True)
    with pymupdf.open(source) as doc, pymupdf.open(target) as live:
        snapshots = ReviewSnapshotStore(workspace)
        snapshots.capture(doc, "first", 1, 0, identify_file(str(source)))
        engine = ReviewApplicationWorker(snapshots)
        data = {"snapshot_id": snapshots.snapshot.snapshot_id, "job_id": uuid4().hex,
                "annotation_id": uuid4().hex, "proposal": proposal("parola", operation="delete")}
        proof = engine.localize(data)
        confirmation = {**data, **proof, "command_id": uuid4().hex}
        with pytest.raises(ReviewError, match="cambiato"):
            engine.confirm(confirmation, WorkerTextService("other", 1, live), identify_file(str(target)))
        result = engine.confirm(confirmation, WorkerTextService("first", 2, live), identify_file(str(target)))
        assert result["status"] == "target_changed"
        confirmation["location"]["localization"]["quads"] = []
        with pytest.raises(ReviewError, match="non valida"):
            engine.confirm(confirmation, WorkerTextService("first", 2, live), identify_file(str(target)))


def verify_m20_input(path: Path, first: int, last: int) -> None:
    from experiments.m20.review import PageInterval, compose_prompt, request_body

    pdf = path.read_bytes()
    target = PageInterval(first, last)
    pages = PageInterval(first - 1, last + 1)
    prompt = compose_prompt("Fixture M21.2", pages, {})
    request = json.loads(request_body(pdf, target, "offline-test", "medium", 1000, prompt))
    inline = request["input"][0]["content"][-1]
    assert inline["type"] == "input_file"
    prefix, data = inline["file_data"].split(",", 1)
    assert prefix == "data:application/pdf;base64"
    assert b64decode(data, validate=True) == pdf


if __name__ == "__main__":
    path = Path(sys.argv[2])
    if sys.argv[1] == "make":
        make_pdf(path, int(sys.argv[3]), int(sys.argv[4]) if len(sys.argv) > 4 else 0, annotated=True)
    elif sys.argv[1] == "verify-m20":
        verify_m20_input(path, int(sys.argv[3]), int(sys.argv[4]))
    elif sys.argv[1] == "make-application":
        make_application_pdf(path)
    elif sys.argv[1] == "make-insert-examples":
        make_insert_example_pdf(path)
    elif sys.argv[1] == "make-language":
        make_language_pdf(path)
    elif sys.argv[1] == "make-multimodal":
        make_multimodal_pdf(path)
    elif sys.argv[1] == "verify-repeated-label":
        verify_repeated_label_context()
    elif sys.argv[1] == "verify-code-wrap":
        verify_code_wrap()
    elif sys.argv[1] == "verify-context-recovery":
        verify_context_recovery()
    elif sys.argv[1] == "inspect-application":
        print(json.dumps(application_pdf_state(path), ensure_ascii=True))
    elif sys.argv[1] == "verify-application-evidence":
        verify_application_evidence(path)
    else:
        print(json.dumps(pdf_state(path), ensure_ascii=True))
