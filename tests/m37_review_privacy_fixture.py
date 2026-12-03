"""Synthetic PDFs, comparisons and timing for multimodal extract privacy."""

import json
from pathlib import Path
from random import Random
from statistics import median
import sys
from time import perf_counter

import pymupdf

from pdf_annotator.services.review_batches import ReviewSnapshot
from pdf_annotator.worker.review_snapshot import fingerprint, write_extract
from pdf_annotator.worker.save_validation import _parse, semantic_digest


_MARKERS = (
    b"ACCESSORY_STANDARD", b"ACCESSORY_CUSTOM", b"ACCESSORY_XMP", b"ACCESSORY_PIECE",
    b"ACCESSORY_DOCUMENT_FILE", b"ACCESSORY_ANNOT_FILE", b"ACCESSORY_AF",
    b"ACCESSORY_ORPHAN", b"ACCESSORY_PRIOR_REVISION",
)


def _stream(pdf, definition, data):
    xref = pdf.get_new_xref()
    pdf.update_object(xref, definition)
    pdf.update_stream(xref, data)
    return xref


def make(path, mode):
    rng = Random(37)
    with pymupdf.open() as pdf:
        image = 0
        for index in range(5):
            page = pdf.new_page(width=340, height=440)
            page.insert_text((60, 110), f"Pagina {index}. Correzione preesistente. Correzione nuova.")
            page.draw_rect((60, 175, 240, 260), color=(0.2, 0.6, 0.3), fill=(0.9, 0.9, 0.4), width=2)
            if image == 0:
                pix = pymupdf.Pixmap(pymupdf.csRGB, 44, 44, rng.randbytes(44 * 44 * 3), False)
                image = page.insert_image((80, 188, 180, 246), pixmap=pix)
            else:
                page.insert_image((80, 188, 180, 246), xref=image)
            if index == 2:
                # The same PDF name can label a rendering resource instead of metadata.
                resource_xref = int(pdf.xref_get_key(page.xref, "Resources")[1].split()[0])
                image_name = page.get_images()[0][7]
                pdf.xref_set_key(resource_xref, "XObject/Metadata", f"{image} 0 R")
                pdf.xref_set_key(resource_xref, f"XObject/{image_name}", "null")
                content_xref = page.get_contents()[-1]
                content = pdf.xref_stream(content_xref)
                assert f"/{image_name} Do".encode() in content
                pdf.update_stream(content_xref, content.replace(f"/{image_name} Do".encode(), b"/Metadata Do"))
                attachment = page.add_file_annot((100, 145), _MARKERS[5] + rng.randbytes(128 * 1024),
                                                "private-attachment.txt")
                attachment.set_info(content="Commento dell’allegato", title="Autore di prova")
                if mode == "missing-appearance":
                    pdf.xref_set_key(attachment.xref, "AP", "null")
                page.set_cropbox(pymupdf.Rect(15, 25, 322, 411))
                page.set_rotation(90)
            if index == 3:
                page.set_rotation(180)
        pdf.set_metadata({"author": _MARKERS[8].decode(), "subject": "Informazioni sintetiche"})
        pdf.set_xml_metadata("<xmpmeta>ACCESSORY_XMP</xmpmeta>")
        catalog = pdf.pdf_catalog()
        pdf.embfile_add("private-document.txt", _MARKERS[4] + rng.randbytes(128 * 1024))
        page = pdf[2]
        extra = _stream(pdf, "<<>>", _MARKERS[6] + rng.randbytes(128 * 1024))
        pdf.xref_set_key(page.xref, "AF", f"[<< /Type /Filespec /F (private-af.txt) /EF << /F {extra} 0 R >> >>]")
        if mode == "shared-attachment":
            # The untyped embedded stream also has a different surviving reference.
            pdf.xref_set_key(page.xref, "UnknownFileLink", f"{extra} 0 R")
        xmp = _stream(pdf, "<< /Type /Metadata /Subtype /XML >>", b"<xmp>ACCESSORY_XMP: image</xmp>")
        pdf.xref_set_key(image, "Metadata", f"{xmp} 0 R")
        piece = _stream(pdf, "<<>>", _MARKERS[3])
        pdf.xref_set_key(page.xref, "PieceInfo",
                         f"<< /Editor << /LastModified (D:20260101) /Private {piece} 0 R >> >>")
        pdf.xref_set_key(catalog, "PageMode", "/UseAttachments")
        _stream(pdf, "<<>>", _MARKERS[7])
        pdf.save(path, garbage=0)
    with pymupdf.open(path) as pdf:
        info = int(pdf.xref_get_key(-1, "Info")[1].split()[0])
        pdf.xref_set_key(info, "Author", f"({_MARKERS[0].decode()})")
        pdf.xref_set_key(info, "PrivateVendor", f"({_MARKERS[1].decode()})")
        pdf.saveIncr()


def _native_annotations(pdf, page):
    rows = [xref for xref, _, _ in page.annot_xrefs()]
    positions = {xref: i for i, xref in enumerate(rows)}
    for xref in rows:
        obj = _parse(pdf.xref_object(xref))
        if obj["/Subtype"] == "/FileAttachment":
            obj["/Subtype"] = "/Stamp"
            obj.pop("/Name", None)
            obj.pop("/FS")
        if "/P" in obj:
            assert obj.pop("/P").number == page.xref
        for key in ("/IRT", "/Popup", "/Parent"):
            if key in obj:
                obj[key] = positions[obj[key].number]
        if "/AP" in obj:
            obj["/AP"] = semantic_digest(pdf, roots=obj["/AP"])
        yield obj


def verify(snapshot, payload, expected_name):
    data = payload.read_bytes()
    assert data.count(b"\nstartxref") == 1 and data.count(b"\n%%EOF") == 1
    with pymupdf.open(snapshot) as source, pymupdf.open(payload) as extract:
        assert extract.page_count == 3
        assert source.metadata["author"] == "ACCESSORY_STANDARD"
        assert source.embfile_names() == ["private-document.txt"] and source.get_xml_metadata()
        assert extract.embfile_names() == [] and extract.get_xml_metadata() == ""
        assert extract.xref_get_key(-1, "Info")[0] == "null"
        assert extract.xref_get_key(-1, "Prev")[0] == "null"
        assert extract.xref_get_key(-1, "ID")[0] == "null"
        for marker in _MARKERS:
            assert marker not in data
        for xref in range(1, extract.xref_length()):
            definition = extract.xref_object(xref).encode("utf-8")
            for name in (b"/Type /Metadata", b"/EmbeddedFiles", b"/EmbeddedFile", b"/Filespec",
                         b"/FileAttachment", b"/PieceInfo", b"/EF ", b"/AF "):
                assert name not in definition
            stream = extract.xref_stream(xref) if extract.xref_is_stream(xref) else b""
            for marker in _MARKERS:
                assert marker not in definition and marker not in stream
        for original, prepared in zip(list(source)[1:4], extract, strict=True):
            assert (prepared.rect, prepared.mediabox, prepared.cropbox, prepared.rotation) == (
                original.rect, original.mediabox, original.cropbox, original.rotation)
            assert prepared.read_contents() == original.read_contents()
            flags = pymupdf.TEXTFLAGS_RAWDICT & ~pymupdf.TEXT_PRESERVE_IMAGES
            assert prepared.get_text("rawdict", flags=flags) == original.get_text("rawdict", flags=flags)
            for show_annotations in (False, True):
                assert prepared.get_pixmap(annots=show_annotations).samples == original.get_pixmap(
                    annots=show_annotations).samples
            assert list(_native_annotations(extract, prepared)) == list(_native_annotations(source, original))
        assert len({page.get_images()[0][0] for page in extract}) == 1
        page = extract[1]
        image = page.get_images()[0]
        assert image[7] == "Metadata"
        assert extract.xref_get_key(image[0], "Metadata")[0] == "null"
        annotations = list(page.annots())
        assert any(annot.type[1] == "Stamp" and annot.info["content"] == "Commento dell’allegato"
                   for annot in annotations)
        assert any(annot.info["id"] == expected_name for annot in annotations)
        assert any(annot.irt_xref and annot.info["content"] == "Motivazione preesistente"
                   for annot in annotations)


def benchmark(path, output):
    with pymupdf.open(path) as source:
        pages = source.page_count
    snapshot = ReviewSnapshot("bench", "bench", 1, 0, pages, fingerprint(path), path.stat().st_size, str(path))

    def previous():
        with pymupdf.open(path) as subset:
            subset.select(range(1, 4))
            subset.save(output, garbage=3, deflate=True, no_new_id=True, raise_on_repair=True)

    modes = (previous, lambda: write_extract(snapshot, 1, 3, output))
    for operation in modes:
        operation()
    elapsed = [[], []]
    sizes = [None, None]
    for i in range(20):
        for mode in (i % 2, 1 - i % 2):
            start = perf_counter()
            modes[mode]()
            elapsed[mode].append((perf_counter() - start) * 1000)
            sizes[mode] = output.stat().st_size
    print(json.dumps({"median_ms": [round(median(times), 3) for times in elapsed], "bytes": sizes}))


if __name__ == "__main__":
    operation, path, *args = sys.argv[1:]
    if operation == "make":
        make(Path(path), *args)
    elif operation == "verify":
        verify(Path(path), Path(args[0]), *args[1:])
    elif operation == "benchmark":
        benchmark(Path(path), Path(args[0]))
