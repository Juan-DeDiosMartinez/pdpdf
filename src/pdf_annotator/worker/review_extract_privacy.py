"""Remove accessory PDF objects from the disposable multimodal extract."""

from collections.abc import Iterable, Iterator
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import pymupdf
    from pymupdf.mupdf import PdfObj


class UnsafeReviewExtract(ValueError):
    """The extract cannot be stripped without affecting its retained graph."""


_RESOURCE_MAPS = frozenset({"ColorSpace", "ExtGState", "Font", "Pattern", "Properties", "Shading", "XObject"})
_NAMED_MAPS = frozenset({"CharProcs", "Colorants"})
_ACCESSORY_TYPES = frozenset({"Metadata", "EmbeddedFile", "Filespec", "FileSpec"})
_UNSUPPORTED_MEDIA = frozenset({"3D", "Movie", "RichMedia", "Sound"})


class ReviewExtractPrivacy:
    def __init__(self, doc: "pymupdf.Document") -> None:
        from pymupdf import mupdf

        self.m = mupdf
        self.pdf = mupdf.pdf_document_from_fz_document(doc.this)
        self.trailer = mupdf.pdf_trailer(self.pdf)
        self.limit = doc.xref_length()
        self.removed: set[int] = set()

    def name(self, obj: "PdfObj", key: str) -> str:
        return self.m.pdf_to_name(self.m.pdf_dict_gets(obj, key))

    def objects(self, roots: Iterable[tuple["PdfObj", str]]) -> Iterator[tuple["PdfObj", int, bool, str]]:
        """Walk direct containers and visit each indirect object once per role."""
        m = self.m
        seen = set()
        stack = list(roots)
        while stack:
            obj, role = stack.pop()
            xref = 0
            stream = False
            if m.pdf_is_indirect(obj):
                xref = m.pdf_to_num(obj)
                if not 0 < xref < self.limit:
                    raise UnsafeReviewExtract("Invalid indirect reference")
                address = xref, role
                if address in seen:
                    continue
                if ((role == "names" and any((xref, other) in seen for other in ("", "resources", "appearance")))
                        or (role != "names" and (xref, "names") in seen)):
                    raise UnsafeReviewExtract("A PDF name map also has an incompatible role")
                seen.add(address)
                stream = bool(m.pdf_is_stream(obj))
                obj = m.pdf_resolve_indirect(obj)
                if m.pdf_is_null(obj):
                    raise UnsafeReviewExtract("Unresolved indirect reference")
            if m.pdf_is_dict(obj):
                yield obj, xref, stream, role
                for index in range(m.pdf_dict_len(obj)):
                    key = m.pdf_to_name(m.pdf_dict_get_key(obj, index))
                    value = m.pdf_dict_get_val(obj, index)
                    child = ""
                    if role == "resources" and key in _RESOURCE_MAPS:
                        child = "names"
                    elif role == "appearance" and not m.pdf_is_stream(value):
                        child = "names"
                    elif role != "names":
                        if key in ("Resources", "DR"):
                            child = "resources"
                        elif key == "AP":
                            child = "appearance"
                        elif key in _NAMED_MAPS:
                            child = "names"
                    stack.append((value, child))
            else:
                yield obj, xref, stream, role
                if m.pdf_is_array(obj):
                    stack.extend((m.pdf_array_get(obj, i), "") for i in range(m.pdf_array_len(obj)))

    def drop(self, obj: "PdfObj", key: str) -> None:
        m = self.m
        value = m.pdf_dict_gets(obj, key)
        if not m.pdf_is_null(value):
            self.removed.update(xref for _, xref, _, _ in self.objects([(value, "")]) if xref)
            m.pdf_dict_dels(obj, key)

    def strip_catalog(self) -> None:
        m = self.m
        catalog = m.pdf_dict_gets(self.trailer, "Root")
        for key in ("Info", "ID", "AdditionalStreams"):
            self.drop(self.trailer, key)
        names = m.pdf_dict_gets(catalog, "Names")
        if m.pdf_is_dict(names):
            self.drop(names, "EmbeddedFiles")
        for key in ("AF", "Metadata", "PieceInfo", "LastModified", "Collection", "SpiderInfo"):
            self.drop(catalog, key)
        if self.name(catalog, "PageMode") == "UseAttachments":
            m.pdf_dict_dels(catalog, "PageMode")

    def strip_pages(self) -> None:
        m = self.m
        self.trailer = m.pdf_trailer(self.pdf)
        self.limit = m.pdf_xref_len(self.pdf)
        catalog = m.pdf_dict_gets(self.trailer, "Root")
        for obj, _, stream, role in self.objects([(catalog, "")]):
            if not m.pdf_is_dict(obj) or role == "names":
                continue
            kind = self.name(obj, "Type")
            subtype = self.name(obj, "Subtype")
            self.drop(obj, "AF")
            self.drop(obj, "Metadata")
            if kind in ("Page", "Catalog") or (stream and subtype == "Form"):
                self.drop(obj, "PieceInfo")
                self.drop(obj, "LastModified")
            if kind == "Page":
                self.drop(obj, "Thumb")
            if subtype == "FileAttachment":
                appearance = m.pdf_dict_gets(m.pdf_dict_gets(obj, "AP"), "N")
                if not m.pdf_is_stream(appearance) or self.name(appearance, "Subtype") != "Form":
                    raise UnsafeReviewExtract("File attachment has no independent normal appearance")
                # The existing form paints the icon. Keep the markup object and
                # its links, but eliminate the interactive file attachment.
                self.drop(obj, "FS")
                self.drop(obj, "Name")
                m.pdf_dict_puts(obj, "Subtype", m.pdf_new_name("Stamp"))

        self.check([(catalog, "")])

    def check(self, roots) -> set[int]:
        m = self.m
        reachable = set()
        for obj, xref, stream, role in self.objects(roots):
            if xref:
                reachable.add(xref)
            if xref in self.removed:
                raise UnsafeReviewExtract("A removed accessory object is still reachable")
            if not m.pdf_is_dict(obj):
                continue
            kind = self.name(obj, "Type")
            subtype = self.name(obj, "Subtype")
            if (kind in _ACCESSORY_TYPES or subtype == "FileAttachment"
                    or (stream and subtype == "XML")):
                raise UnsafeReviewExtract("A file or metadata object remains in the extract")
            if (kind == "Sound" or subtype in _UNSUPPORTED_MEDIA
                    or self.name(obj, "S") in ("GoToE", "Movie", "Rendition", "Sound")):
                raise UnsafeReviewExtract("A multimedia or embedded-document reference remains")
            keys = () if role == "names" else ("AF", "Metadata", "EmbeddedFiles", "EF", "RF")
            if stream:
                keys += ("F", "FFilter", "FDecodeParms")
            if any(not m.pdf_is_null(m.pdf_dict_gets(obj, key)) for key in keys):
                raise UnsafeReviewExtract("A file or metadata reference remains in the extract")
        return reachable


def verify_review_extract(doc: "pymupdf.Document", page_count: int) -> None:
    graph = ReviewExtractPrivacy(doc)
    m = graph.m
    trailer_keys = {m.pdf_to_name(m.pdf_dict_get_key(graph.trailer, i))
                    for i in range(m.pdf_dict_len(graph.trailer))}
    if (doc.is_repaired or doc.page_count != page_count
            or trailer_keys - {"Root", "Size"}):
        raise UnsafeReviewExtract("The extract is not a clean standalone PDF")
    reachable = graph.check([(m.pdf_dict_gets(graph.trailer, "Root"), "")])
    # The full save compacts the xref table and writes no object streams.
    # Reject unexpected objects, even if a PDF reader would ignore them.
    if len(reachable) != graph.limit - 1:
        raise UnsafeReviewExtract("Unexpected objects remain in the extract")
