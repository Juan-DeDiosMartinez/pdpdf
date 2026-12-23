"""App-owned PDF FreeText adapter, confined to the document worker process."""

from dataclasses import replace
from html import escape
from typing import Any, Callable

from ..domain.annotation_commands import (CreateFreeText, DeleteAnnotation, MoveFreeText,
                                           ResizeFreeText, TransferFreeText, UpdateFreeText)
from ..domain.annotation_models import AnnotationModel, AnnotationOwnership
from ..domain.errors import DomainValidationError, MutationErrorCode
from ..domain.free_text_layout import TEXT_BOX_CONTENT_PADDING
from ..domain.geometry import PdfPoint, PdfRect
from ..domain.identifiers import PdfBackingReference
from ..domain.kinds import AnnotationKind
from ..domain.rich_text import RichText, RichTextRun
from ..domain.styles import FreeTextStyle
from ..domain.targets import RectTarget
from .annotation_dispatch import AppliedMutation

_WORD_WRAP = "overflow-wrap:break-word;"


def create_free_text(document: Any, command: CreateFreeText) -> AppliedMutation:
    page = document.load_page(command.target.page_index)
    rect = command.target.rect
    cap = rect.x1 - rect.x0 if command.fit_to_text else None
    if command.fit_to_text:
        rect = _fit_rect(page, rect, command.rich_text, command.style, cap)
    target = RectTarget(command.target.page_index, rect)
    annotation = _add(document, page, rect, command.rich_text, command.style,
                      command.annotation_id.value, wrap=command.fit_to_text,
                      author=command.metadata.author if command.metadata else None)
    model = AnnotationModel(
        command.annotation_id, command.context.document_id, command.context.document_generation,
        AnnotationKind.TEXT_BOX, target, command.text, command.style,
        AnnotationOwnership.CREATED_BY_APP, command.context.source,
        PdfBackingReference(command.annotation_id.value, annotation.xref), command.rich_text,
        command.metadata, cap)
    return AppliedMutation(annotation=model)


def update_free_text(document: Any, command: UpdateFreeText,
                     model: AnnotationModel) -> AppliedMutation:
    rect = model.target.rect
    if command.fit_to_text:
        rect = _fit_rect(document.load_page(model.page_index), rect, command.rich_text,
                         command.style, model.auto_fit_width)
    return _replace(document, model, rect, command.rich_text, command.style, wrap=command.fit_to_text)


def move_free_text(document: Any, command: MoveFreeText,
                   model: AnnotationModel) -> AppliedMutation:
    rect = _translate_clamped(model.target.rect, document.load_page(command.page_index),
                              command.delta_x, command.delta_y)
    if rect == model.target.rect:
        raise DomainValidationError(MutationErrorCode.INVALID_GEOMETRY)
    return _replace(document, model, rect, _model_rich_text(model), model.style)


def resize_free_text(document: Any, command: ResizeFreeText,
                     model: AnnotationModel) -> AppliedMutation:
    rich_text = _model_rich_text(model)
    return _replace(document, replace(model, auto_fit_width=None), command.target.rect,
                    rich_text, model.style, validate_fit=True)


def transfer_free_text(document: Any, command: TransferFreeText,
                       model: AnnotationModel) -> AppliedMutation:
    if (model.kind != AnnotationKind.TEXT_BOX or not isinstance(model.target, RectTarget)
            or not isinstance(model.style, FreeTextStyle) or model.text is None):
        raise DomainValidationError(MutationErrorCode.ANNOTATION_NOT_FOUND)
    rich_text = _model_rich_text(model)
    source_page = document.load_page(command.source_page_index)
    existing = _find(source_page, model.annotation_id.value)
    if existing is None:
        raise DomainValidationError(MutationErrorCode.ANNOTATION_NOT_FOUND)
    destination_page = document.load_page(command.target.page_index)
    replacement = None
    try:
        replacement = _add(document, destination_page, command.target.rect, rich_text,
                           model.style, model.annotation_id.value, wrap=_has_word_wrap(document, existing),
                           author=existing.info.get("title") or None)
        source_page.delete_annot(existing)
    except Exception:
        if replacement is not None:
            destination_page.delete_annot(replacement)
        raise
    updated = AnnotationModel(
        model.annotation_id, model.document_id, model.document_generation,
        AnnotationKind.TEXT_BOX, command.target, model.text, model.style,
        model.ownership, model.source,
        PdfBackingReference(model.annotation_id.value, replacement.xref), rich_text, model.metadata,
        model.auto_fit_width)
    return AppliedMutation(annotation=updated)


def delete_free_text(document: Any, command: DeleteAnnotation) -> AppliedMutation:
    page = document.load_page(command.page_index)
    annotation = _find(page, command.annotation_id.value)
    if annotation is None:
        raise DomainValidationError(MutationErrorCode.ANNOTATION_NOT_FOUND)
    page.delete_annot(annotation)
    return AppliedMutation()


def _replace(document: Any, model: AnnotationModel, rect: PdfRect, rich_text: RichText,
             style: FreeTextStyle, *, wrap: bool = False, validate_fit: bool = False) -> AppliedMutation:
    if (model.kind != AnnotationKind.TEXT_BOX or not isinstance(model.target, RectTarget)
            or not isinstance(model.style, FreeTextStyle) or model.text is None):
        raise DomainValidationError(MutationErrorCode.ANNOTATION_NOT_FOUND)
    page = document.load_page(model.page_index)
    existing = _find(page, model.annotation_id.value)
    if existing is None:
        raise DomainValidationError(MutationErrorCode.ANNOTATION_NOT_FOUND)
    wrap = wrap or _has_word_wrap(document, existing)
    if validate_fit:
        _check_resize_fit(rect, rich_text, style, wrap=wrap)
    replacement = None
    try:
        replacement = _add(document, page, rect, rich_text, style, model.annotation_id.value,
                           wrap=wrap,
                           author=existing.info.get("title") or None)
        page.delete_annot(existing)
        target = RectTarget(model.page_index, rect)
        updated = AnnotationModel(
            model.annotation_id, model.document_id, model.document_generation,
            AnnotationKind.TEXT_BOX, target, rich_text.plain, style, model.ownership, model.source,
            PdfBackingReference(model.annotation_id.value, replacement.xref), rich_text, model.metadata,
            model.auto_fit_width)
        return AppliedMutation(annotation=updated)
    except Exception:
        if replacement is not None:
            page.delete_annot(replacement)
        raise


def _text_insets(style: FreeTextStyle) -> tuple[float, float]:
    # Match the native rich FreeText Story defaults. Its text area subtracts
    # three times the padding (twice the stroke width); keep a further small
    # reserve for the visible glyph edges and the native clip.
    return (6 * style.border_width + 2 * TEXT_BOX_CONTENT_PADDING,
            2 * (style.border_width + TEXT_BOX_CONTENT_PADDING))


def _text_height_measure(rich: RichText, style: FreeTextStyle, available_height: float,
                         *, wrap: bool) -> Callable[[float], float]:
    import pymupdf

    story = pymupdf.Story(_rich_markup(rich, wrap=wrap), em=style.font_size, user_css=(
        "@page{margin:0} body{margin:0;line-height:1.2;white-space:pre-wrap;} p{margin:0} "
        f"body{{{_default_style(style)}}}"))

    def measure(content_width: float) -> float:
        if content_width <= 0 or available_height <= 0:
            return float("inf")
        story.reset()
        more, filled = story.place((0, 0, content_width, available_height))
        return float("inf") if more or filled[2] > content_width + .01 else filled[3]

    return measure


def _check_resize_fit(rect: PdfRect, rich: RichText, style: FreeTextStyle, *, wrap: bool) -> None:
    horizontal_inset, vertical_inset = _text_insets(style)
    available_height = rect.y1 - rect.y0 - vertical_inset
    measure = _text_height_measure(rich, style, available_height, wrap=wrap)
    if measure(rect.x1 - rect.x0 - horizontal_inset) > available_height:
        raise DomainValidationError(MutationErrorCode.TEXT_OVERFLOW)


def _fit_rect(page: Any, rect: PdfRect, rich: RichText, style: FreeTextStyle,
              cap: float | None, *, anchor: PdfPoint | None = None) -> PdfRect:
    stroke = style.border_width / 2
    page_width, page_height = _unrotated_size(page)
    horizontal_inset, vertical_inset = _text_insets(style)
    width = min(cap, page_width - 2 * stroke) if cap is not None else rect.x1 - rect.x0
    measure = _text_height_measure(rich, style, page_height - vertical_inset, wrap=True)
    content_width = width - horizontal_inset
    height = measure(content_width)
    if cap is not None and height < float("inf"):
        # If the cap already wraps the text, retain it. Otherwise find the
        # smallest width that preserves the unwrapped height (including LFs).
        if height <= measure(1_000_000) + .01:
            low, high = min(content_width, max(1.0, 12 - horizontal_inset)), content_width
            while high - low > .125:
                middle = (low + high) / 2
                if measure(middle) <= height + .01:
                    high = middle
                else:
                    low = middle
            width = high + horizontal_inset
    height = max(12.0, height + vertical_inset)
    if height > page_height or width > page_width:
        raise DomainValidationError(MutationErrorCode.TEXT_OVERFLOW)
    if cap is None and height <= rect.y1 - rect.y0:
        return rect
    # Prefer space for the stroke, but retain a manually chosen width even if
    # the box already spans the entire page.
    edge_x = min(stroke, (page_width - width) / 2)
    edge_y = min(stroke, (page_height - height) / 2)
    x = max(edge_x, min(rect.x0, page_width - edge_x - width))
    y = max(edge_y, min(rect.y0, page_height - edge_y - height))
    if anchor is not None and x <= anchor.x <= x + width and y <= anchor.y <= y + height:
        gap = 1.0
        positions = ((anchor.x - width - gap, y), (anchor.x + gap, y),
                     (x, anchor.y - height - gap), (x, anchor.y + gap))
        valid = [(a, b) for a, b in positions if edge_x <= a <= page_width - edge_x - width
                 and edge_y <= b <= page_height - edge_y - height]
        if not valid:
            raise DomainValidationError(MutationErrorCode.TEXT_OVERFLOW)
        x, y = min(valid, key=lambda point: abs(point[0] - x) + abs(point[1] - y))
    return PdfRect(x, y, x + width, y + height)


def _add(document: Any, page: Any, rect: PdfRect, rich_text: RichText, style: FreeTextStyle,
         annotation_id: str, *, callout=None, author: str | None = None, wrap: bool = False) -> Any:
    import pymupdf

    annotation = page.add_freetext_annot(
        # ``add_freetext_annot`` creates the native rich-text FreeText shell
        # that is required by the pinned API for independent fill and border.
        # Its built-in /RC wrapper has a misspelled XHTML namespace, however.
        # Install our fixed, escaped Acrobat-compatible /RC before the final
        # appearance update so both Acrobat editing and the generated /AP use
        # the same semantic rich text.
        (rect.x0, rect.y0, rect.x1, rect.y1), "", richtext=True,
        style="margin:0;", fill_color=_color(style.fill), border_color=_color(style.border),
        border_width=style.border_width, opacity=style.opacity,
        **({"callout": callout, "line_end": pymupdf.PDF_ANNOT_LE_OPEN_ARROW} if callout else {}))
    if author is not None:
        try:
            annotation.set_info(title=author)
        except Exception:
            page.delete_annot(annotation)
            raise
    # In an Acrobat-authored rich FreeText, /C is the fill and /DA supplies the
    # fallback/border color; actual rich text color belongs to /RC. Keeping
    # that split prevents a colored first run from changing the border.
    default = rich_text.runs[0]
    _family, resource = _pdf_font(style.font_family)
    da = f"{_pdf_rgb(style.border)} rg /{resource} {style.font_size:g} Tf"
    document.xref_set_key(annotation.xref, "RC", pymupdf.get_pdf_str(_rich_markup(rich_text, wrap=wrap)))
    document.xref_set_key(annotation.xref, "DS", pymupdf.get_pdf_str(_default_style(style)))
    document.xref_set_key(annotation.xref, "DA", pymupdf.get_pdf_str(da))
    if callout is None:
        document.xref_set_key(annotation.xref, "CL", "null")
    document.xref_set_key(annotation.xref, "NM", pymupdf.get_pdf_str(annotation_id))
    annotation.update(opacity=style.opacity, text_color=_color(style.border),
                      fill_color=_color(style.fill))
    document.xref_set_key(annotation.xref, "Contents", pymupdf.get_pdf_str(rich_text.plain))
    return annotation


def _find(page: Any, annotation_id: str) -> Any | None:
    for annotation in page.annots() or ():
        info = annotation.info or {}
        if annotation.type[1] == "FreeText" and info.get("id") == annotation_id:
            return annotation
    return None


def _has_word_wrap(document: Any, annotation: Any) -> bool:
    # Inspect the opening body tag only, never the user's text in a span.
    markup = document.xref_get_key(annotation.xref, "RC")[1]
    return _WORD_WRAP in markup.partition("<body")[2].partition(">")[0]


def _rich_markup(rich_text: RichText, *, wrap: bool = False) -> str:
    """Generate the only Acrobat-compatible XHTML accepted by the worker.

    User input never becomes markup. All text is escaped before its small,
    deterministic ``/RC`` representation is assembled.
    """
    first = rich_text.runs[0]
    body_style = _run_css(first) + "text-align:left;font-stretch:normal;"
    if wrap:
        body_style += _WORD_WRAP
    return ('<?xml version="1.0"?><body xmlns="http://www.w3.org/1999/xhtml" '
            'xmlns:xfa="http://www.xfa.org/schema/xfa-data/1.0/" '
            'xfa:APIVersion="Acrobat:26.1.0" xfa:spec="2.0.2" '
            f'style="{body_style}"><p dir="ltr">' + "".join(
        f'<span style="{_run_css(run)}">'
        # XML parsers normalize a literal CR to LF. Encode every app-visible
        # paragraph separator so a canonical /RC round-trip compares exactly
        # to /Contents (including imported Acrobat CR separators).
        + escape(run.text, quote=True).replace("\r\n", "&#13;").replace("\r", "&#13;")
        .replace("\n", "&#13;") + "</span>"
        for run in rich_text.runs) + "</p></body>")


def _run_css(run: RichTextRun) -> str:
    family = _acrobat_css_family(run.font_family)
    return (f"font-family:{family};font-size:{run.font_size:g}pt;color:{_css_rgb(run.color)};"
            f"font-weight:{'bold' if run.bold else 'normal'};"
            f"font-style:{'italic' if run.italic else 'normal'};")


def _default_style(style: FreeTextStyle) -> str:
    """Match the semantic /DS shape used by Acrobat-authored FreeText."""
    family = _acrobat_css_family(style.font_family)
    return (f"font: {family},sans-serif {style.font_size:.1f}pt; "
            f"text-align:left; color:{_css_rgb(style.border)} ")


def _color(color) -> tuple[float, float, float] | None:
    return None if color is None else (color.red, color.green, color.blue)


def _css_rgb(color) -> str:
    return "#%02x%02x%02x" % tuple(round(value * 255) for value in (color.red, color.green, color.blue))


def _pdf_rgb(color) -> str:
    return " ".join(f"{value:g}" for value in (color.red, color.green, color.blue))


def _pdf_font(family: str) -> tuple[str, str]:
    return {"Helvetica": ("Helvetica", "Helv"), "Times": ("Times-Roman", "TiRo"),
            "Courier": ("Courier", "Cour")}[family]


def _acrobat_css_family(family: str) -> str:
    """Return Acrobat's editable-XHTML family, not the PDF resource name.

    Acrobat's own FreeText profile uses ``/TiRo`` and ``/CourierStd`` in
    ``/AP``, but serializes their editor state as ``Times`` and ``'Courier
    Std'`` in ``/RC``. Supplying PostScript names such as ``Times-Roman`` in
    ``/RC`` makes Acrobat substitute a different editor font on activation.
    """
    return {"Helvetica": "Helvetica", "Times": "Times",
            "Courier": "'Courier Std'"}[family]


def _model_rich_text(model: AnnotationModel) -> RichText:
    if model.rich_text is not None:
        return model.rich_text
    if not isinstance(model.style, FreeTextStyle) or model.text is None:
        raise DomainValidationError(MutationErrorCode.ANNOTATION_NOT_FOUND)
    return RichText.plain_text(model.text, font_family=model.style.font_family,
                               font_size=model.style.font_size, color=model.style.text)


def _translate_clamped(rect: PdfRect, page: Any, delta_x: float, delta_y: float) -> PdfRect:
    width, height = _unrotated_size(page)
    dx = min(width - rect.x1, max(-rect.x0, float(delta_x)))
    dy = min(height - rect.y1, max(-rect.y0, float(delta_y)))
    return PdfRect(rect.x0 + dx, rect.y0 + dy, rect.x1 + dx, rect.y1 + dy)


def _unrotated_size(page: Any) -> tuple[float, float]:
    width, height = page.rect.width, page.rect.height
    return (height, width) if page.rotation in (90, 270) else (width, height)
