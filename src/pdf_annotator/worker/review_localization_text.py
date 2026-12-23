"""Native PDF text runs and reversible matching for the M20.2 experiment."""

from bisect import bisect_left
from dataclasses import dataclass, replace
from itertools import islice
from math import hypot
import re
from typing import Callable, Iterator
import unicodedata

import pymupdf

from pdf_annotator.domain.geometry import PageBounds, PdfPoint, PdfQuad
from pdf_annotator.domain.text import TextCharacter, TextLine, selection_from_characters
from .review_code_wrap import (
    FILE_ATTRIBUTE, MAX_BOUNDARIES, MAX_GRAPHICS, MAX_PREFIX, MAX_QUERY, MEMBER, CodeWrap,
    file_break_offsets, file_separator, member_call_wrap, safe_prefix,
)


EXTRACTION_FLAGS = pymupdf.TEXTFLAGS_RAWDICT & ~(
    pymupdf.TEXT_PRESERVE_IMAGES | pymupdf.TEXT_CID_FOR_UNKNOWN_UNICODE
)
APOSTROPHES = str.maketrans({"’": "'", "‘": "'", "ʼ": "'"})
LIGATURES = dict(zip("ﬀﬁﬂﬃﬄﬅﬆ", ("ff", "fi", "fl", "ffi", "ffl", "st", "st")))
LINE_HYPHEN = re.compile(r"(?<=[^\W\d_])[-\u00ad][^\S\n]*\n[^\S\n]*(?=[^\W\d_])")
SEPARATOR = "\ufffd"


@dataclass(frozen=True)
class TextRun:
    text: str
    glyphs: tuple[TextCharacter | None, ...]
    lines: tuple[TextLine, ...]
    unsupported_insertion_lines: frozenset[int]
    code_font: bool
    code_wraps: tuple[CodeWrap, ...] = ()
    file_breaks: tuple[int, ...] = ()


@dataclass(frozen=True)
class Match:
    run_index: int
    start: int
    end: int  # exclusive index in the original extracted run


@dataclass(frozen=True)
class TextView:
    text: str
    source_spans: tuple[tuple[int, int], ...]


def page_bounds(page: pymupdf.Page) -> PageBounds:
    width, height = page.rect.width, page.rect.height
    return PageBounds(height, width) if page.rotation in (90, 270) else PageBounds(width, height)


def character_quad(direction: tuple[float, float], span: dict, record: dict,
                   bounds: PageBounds) -> PdfQuad | None:
    try:
        raw_quad = pymupdf.recover_char_quad(direction, span, record)
        quad = PdfQuad(*(PdfPoint(point.x, point.y) for point in raw_quad))
    except (ValueError, RuntimeError, ZeroDivisionError):
        return None
    return quad if all(bounds.contains(point) for point in quad.points) else None


def adjacent_lines(previous: dict, current: dict) -> bool:
    ux, uy = previous["dir"]
    vx, vy = current["dir"]
    if ux * vx + uy * vy < .999:
        return False

    def projections(line: dict) -> tuple[float, float, float, float]:
        x0, y0, x1, y1 = line["bbox"]
        corners = ((x0, y0), (x0, y1), (x1, y0), (x1, y1))
        along = [x * ux + y * uy for x, y in corners]
        across = [x * -uy + y * ux for x, y in corners]
        return min(along), max(along), min(across), max(across)

    a0, a1, b0, b1 = projections(previous)
    c0, c1, d0, d1 = projections(current)
    previous_origin = previous["spans"][0]["chars"][0]["origin"]
    current_origin = current["spans"][0]["chars"][0]["origin"]
    step = -(current_origin[0] - previous_origin[0]) * uy + (current_origin[1] - previous_origin[1]) * ux
    height = max(b1 - b0, d1 - d0)
    # Restrict line joins within a block to overlapping reading lanes and plausible leading.
    return max(a0, c0) < min(a1, c1) and .5 * height <= step <= 1.8 * height


def line_groups(lines: list[dict]) -> Iterator[list[dict]]:
    group: list[dict] = []
    for line in lines:
        if group and not adjacent_lines(group[-1], line):
            yield group
            group = []
        group.append(line)
    if group:
        yield group


def is_mark(char: str) -> bool:
    return unicodedata.category(char).startswith("M")


def build_run(raw_lines: list[tuple[int, dict]], bounds: PageBounds) -> TextRun:
    text: list[str] = []
    glyphs: list[TextCharacter | None] = []
    lines: list[TextLine] = []
    unsupported = set()
    code_font = False
    code_wraps: list[CodeWrap] = []
    file_breaks: list[int] = []
    for line_index, (block_index, raw_line) in enumerate(raw_lines):
        if line_index:
            previous_block, previous_line = raw_lines[line_index - 1]
            if text and text[-1] == "." and previous_block == block_index:
                if len(file_breaks) <= MAX_BOUNDARIES and file_separator(previous_line, raw_line):
                    file_breaks.append(len(glyphs))
                if len(code_wraps) <= MAX_BOUNDARIES:
                    wrap = member_call_wrap(previous_line, raw_line, len(glyphs))
                    if wrap is not None:
                        code_wraps.append(wrap)
            text.append("\n")
            glyphs.append(None)
        start = len(glyphs)
        direction = tuple(raw_line["dir"])
        if raw_line["wmode"]:
            unsupported.add(line_index)
        for span in raw_line["spans"]:
            code_font |= bool(span["flags"] & pymupdf.TEXT_FONT_MONOSPACED)
            previous = None
            for record in span["chars"]:
                char = record["c"]
                if not char:
                    continue
                if any(unicodedata.bidirectional(c) in {"R", "AL", "AN"} for c in char):
                    unsupported.add(line_index)
                quad = character_quad(direction, span, record, bounds)
                glyph = None
                if char != SEPARATOR and (char.isprintable() or char.isspace() or char == "\u00ad"):
                    if quad is not None:
                        glyph = TextCharacter(len(glyphs), char, quad, block_index, line_index)
                    elif len(char) == 1 and is_mark(char) and len(glyphs) > start:
                        # Some fonts encode the combining component with zero advance.
                        glyph = glyphs[-1]
                    elif previous is not None and glyphs[-1] is not None and split_ligature(previous, record):
                        # RAWDICT may expand a ligature into a glyph and a zero-width tail.
                        # Use the same indivisible glyph as live range confirmation.
                        old = glyphs[-1]
                        glyph = replace(old, text=old.text + char)
                        glyphs[old.index:] = [glyph] * (len(glyphs) - old.index)
                text.append(char if glyph is not None or char.isspace() else SEPARATOR)
                glyphs.extend([glyph] * len(text[-1]))
                previous = record
        if len(glyphs) > start:
            lines.append(TextLine(line_index, block_index, start, len(glyphs), direction))
    return TextRun("".join(text), tuple(glyphs), tuple(lines), frozenset(unsupported), code_font,
                   tuple(code_wraps), tuple(file_breaks))


def split_ligature(previous: dict, current: dict) -> bool:
    if previous["c"] + current["c"] not in LIGATURES.values():
        return False
    x, y = current["origin"]
    x0, y0, x1, y1 = current["bbox"]
    px, py = previous["origin"]
    return (x0 == x1 and y1 > y0 and x > px and abs(y - py) < .01
            and abs(x - previous["bbox"][2]) < .01)


def block_continuation(previous: dict, current: dict) -> bool:
    if (previous["wmode"] or current["wmode"] or previous["dir"] != (1., 0.)
            or current["dir"] != (1., 0.) or not adjacent_lines(previous, current)):
        return False
    left, right = previous["spans"][-1], current["spans"][0]
    if any(left[key] != right[key] for key in ("font", "flags", "size", "color")):
        return False
    size = right["size"]
    step = right["origin"][1] - left["origin"][1]
    x0, _, x1, _ = previous["bbox"]
    u0, _, u1, _ = current["bbox"]
    # Compare both centered prose and a hanging indent after a label.
    ink_start = next((char["origin"][0] for char in left["chars"] if not char["c"].isspace()), x0)
    return (size <= step <= 1.5 * size and
            min(abs(u0 - x0), abs(u0 - ink_start), abs((u0 + u1 - x0 - x1) / 2)) <= .35 * size)


def same_graphic_region(previous: dict, current: dict, graphics: list[pymupdf.Rect]) -> bool:
    left, right = pymupdf.Rect(previous["bbox"]), pymupdf.Rect(current["bbox"])
    x = (max(left.x0, right.x0) + min(left.x1, right.x1)) / 2
    first, second = pymupdf.Point(x, (left.y0 + left.y1) / 2), pymupdf.Point(x, (right.y0 + right.y1) / 2)
    for graphic in graphics:
        a, b = first in graphic, second in graphic
        if a != b or (not a and graphic.x0 <= x <= graphic.x1 and first.y <= graphic.y0 < graphic.y1 <= second.y):
            return False
    return True


def clear_graphic_path(first: pymupdf.Point, second: pymupdf.Point,
                       graphics: list[pymupdf.Rect]) -> bool:
    path = pymupdf.Rect(first, second).normalize()
    for graphic in graphics:
        a, b = first in graphic, second in graphic
        if a != b or (not a and graphic.x0 <= path.x1 and path.x0 <= graphic.x1
                      and graphic.y0 <= path.y1 and path.y0 <= graphic.y1):
            return False
    return True


def glyph_midpoint(quad: PdfQuad) -> pymupdf.Point:
    return pymupdf.Point((quad.upper_left.x + quad.lower_right.x) / 2,
                         (quad.upper_left.y + quad.lower_right.y) / 2)


def continuous_glyphs(glyphs: tuple[TextCharacter | None, ...]) -> bool:
    previous = None
    for glyph in glyphs:
        if glyph is None:
            return False
        if previous is not None:
            gap = glyph.quad.upper_left.x - previous.upper_right.x
            height = previous.lower_right.y - previous.upper_right.y
            if gap > .5 * height:
                return False
        previous = glyph.quad
    return True


def base_textpage(page: pymupdf.Page, flags: int) -> pymupdf.TextPage:
    # The pinned binding's Page.get_textpage includes annotations. Run only
    # page contents through the same text device in canonical CropBox space,
    # without temporarily changing /Rotate in the live document.
    mupdf = pymupdf.mupdf
    matrix = page.derotation_matrix
    text = mupdf.FzStextPage(mupdf.FzRect(*(page.rect * matrix)))
    device = mupdf.fz_new_stext_device(text, mupdf.FzStextOptions(flags))
    try:
        mupdf.fz_run_page_contents(page.this, device, mupdf.FzMatrix(*matrix), mupdf.FzCookie())
    finally:
        mupdf.fz_close_device(device)
    return pymupdf.TextPage(text)


def base_graphics(page: pymupdf.Page) -> list[pymupdf.Rect]:
    # The pinned get_bboxlog() includes annotations and changes /Rotate.
    # Run its device over page contents only, just as for base_textpage().
    mupdf = pymupdf.mupdf
    log = []
    device = pymupdf.JM_new_bbox_device(log, False)
    try:
        mupdf.fz_run_page_contents(page.this, device, mupdf.FzMatrix(*page.derotation_matrix), mupdf.FzCookie())
    finally:
        mupdf.fz_close_device(device)
    return [pymupdf.Rect(box) for kind, box in log
            if kind in {"fill-path", "stroke-path", "fill-image", "fill-shade"}]


def extract_runs(page: pymupdf.Page, bounds: PageBounds, *,
                 base_only: bool = False) -> tuple[TextRun, ...]:
    if base_only:
        text = base_textpage(page, EXTRACTION_FLAGS)
        from .text_service import MAX_PATHOLOGICAL_PAGE_CHARACTERS
        if len(text.extractText()) > MAX_PATHOLOGICAL_PAGE_CHARACTERS:
            from ..domain.errors import DomainValidationError, MutationErrorCode
            raise DomainValidationError(MutationErrorCode.TEXT_PAGE_TOO_COMPLEX, page_index=page.number)
        raw = text.extractRAWDICT(sort=False)
    else:
        raw = page.get_text("rawdict", flags=EXTRACTION_FLAGS, sort=False)
    groups: list[list[tuple[int, dict]]] = []
    graphics = None
    for block_index, block in enumerate(raw["blocks"]):
        if block["type"] != 0:
            continue
        lines = []
        for line in block["lines"]:
            spans = [span for span in line["spans"] if span["chars"]]
            if spans and hypot(*line["dir"]) > .5:
                lines.append({**line, "spans": spans})
        for group in line_groups(lines):
            if groups and groups[-1][-1][0] == block_index - 1:
                previous, current = groups[-1][-1][1], group[0]
                if block_continuation(previous, current):
                    if graphics is None:
                        graphics = base_graphics(page)
                    if same_graphic_region(previous, current, graphics):
                        groups[-1].extend((block_index, line) for line in group)
                        continue
            groups.append([(block_index, line) for line in group])
    return tuple(build_run(group, bounds) for group in groups)


def normalized(text: str, *, dehyphenate: bool = False) -> TextView:
    """Map each output character to the full original whitespace or Unicode cluster."""
    result: list[str] = []
    spans: list[tuple[int, int]] = []
    removed = {match.start(): match.end() for match in LINE_HYPHEN.finditer(text)} if dehyphenate else {}
    start = 0
    while start < len(text):
        if start in removed:
            start = removed[start]
            continue
        end = start + 1
        if text[start].isspace():
            while end < len(text) and text[end].isspace():
                end += 1
            value = " "
        else:
            while end < len(text) and is_mark(text[end]):
                end += 1
            composed = unicodedata.normalize("NFC", text[start:end]).translate(APOSTROPHES)
            value = "".join(LIGATURES.get(c, c) for c in composed)
        result.append(value)
        spans.extend([(start, end)] * len(value))
        start = end
    return TextView("".join(result), tuple(spans))


def word_character(char: str) -> bool:
    return char.isalnum() or char == "_" or is_mark(char)


def occurrences(text: str, query: str) -> Iterator[tuple[int, int]]:
    if not query.strip() or SEPARATOR in query:
        return
    start = text.find(query)
    while start >= 0:
        end = start + len(query)
        embedded_start = start > 0 and word_character(query[0]) and word_character(text[start - 1])
        embedded_end = end < len(text) and word_character(query[-1]) and word_character(text[end])
        if not embedded_start and not embedded_end:
            yield start, end
        start = text.find(query, start + 1)


class PageMatcher:
    @classmethod
    def for_page(cls, page: pymupdf.Page, *, base_only: bool) -> "PageMatcher":
        bounds = page_bounds(page)
        return cls(extract_runs(page, bounds, base_only=base_only), bounds,
                   graphics=lambda: base_graphics(page))

    def __init__(self, runs: tuple[TextRun, ...], bounds: PageBounds, *,
                 graphics: Callable[[], list[pymupdf.Rect]] = list) -> None:
        self.runs = runs
        self.bounds = bounds
        self._load_graphics = graphics
        self._graphics: list[pymupdf.Rect] | None = None
        self.views = tuple(normalized(run.text) for run in runs)
        self.dehyphenated = {
            index: normalized(run.text, dehyphenate=True) for index, run in enumerate(runs)
            if not run.code_font and LINE_HYPHEN.search(run.text)
        }

    def candidates(self, query: str) -> tuple[str, list[Match]]:
        exact = [Match(index, start, end) for index, run in enumerate(self.runs)
                 for start, end in occurrences(run.text, query)]
        if exact:
            return "text_exact", exact
        return "text_normalized", self.normalized_candidates(query)

    def normalized_candidates(self, query: str) -> list[Match]:
        needle = normalized(query).text
        matches: set[Match] = set()
        for index, ordinary in enumerate(self.views):
            views = [ordinary]
            if index in self.dehyphenated:
                views.append(self.dehyphenated[index])
            for view in views:
                for start, end in occurrences(view.text, needle):
                    spans = view.source_spans
                    if (start and spans[start - 1] == spans[start]) or (
                            end < len(spans) and spans[end] == spans[end - 1]):
                        continue
                    matches.add(Match(index, spans[start][0], spans[end - 1][1]))
        return sorted(matches, key=lambda m: (m.run_index, m.start, m.end))

    def continuous_context(self, match: Match, before: str, after: str) -> bool:
        """Check both sides against native prose, without extending the selection."""
        run = self.runs[match.run_index]
        if run.code_font:
            return False
        prefix = normalized(before).text.strip()
        suffix = normalized(after).text.strip()
        view = self.dehyphenated.get(match.run_index, self.views[match.run_index])
        extent = self._context_extent(run, match, view, prefix, suffix)
        if extent is None:
            return False
        start, end = extent
        # A visible hyphen is ambiguous. Keep it when the unbroken compound
        # occurs on the page, or the next line starts like a new sentence.
        for split in LINE_HYPHEN.finditer(run.text, start, end):
            if not run.text[split.end()].islower():
                return False
            a, b = split.start(), split.end()
            while a and run.text[a - 1].isalpha():
                a -= 1
            while b < len(run.text) and run.text[b].isalpha():
                b += 1
            compound = run.text[a:split.start()] + "-" + run.text[split.end():b]
            if run.text[split.start()] == "-" and any(compound.casefold() in other.text.casefold()
                                                       for other in self.runs):
                return False
        return self._continuous_layout(run, start, end)

    @staticmethod
    def _context_extent(run: TextRun, match: Match, view: TextView,
                        prefix: str, suffix: str) -> tuple[int, int] | None:
        spans = view.source_spans
        left = bisect_left(spans, (match.start,))
        right = bisect_left(spans, (match.end,))
        if (left == right or spans[left][0] != match.start or spans[right - 1][1] != match.end
                or (left and word_character(view.text[left - 1]) and word_character(view.text[left]))
                or (right < len(spans) and word_character(view.text[right - 1]) and word_character(view.text[right]))):
            return None
        lhs, rhs = view.text[:left].rstrip(), view.text[right:].lstrip()
        cut = len(lhs) - len(prefix)
        if (not prefix or not suffix or not lhs.endswith(prefix) or not rhs.startswith(suffix)
                or (cut and word_character(lhs[cut - 1]) and word_character(prefix[0]))
                or (len(rhs) > len(suffix) and word_character(rhs[len(suffix)]) and word_character(suffix[-1]))):
            return None

        start = spans[cut][0]
        end = spans[len(view.text) - len(rhs) + len(suffix) - 1][1]
        if SEPARATOR in run.text[start:end] or run.text.count("\n", start, end) > MAX_BOUNDARIES:
            return None
        return start, end

    def wrapped_file(self, query: str, before: str, after: str) -> Match | None:
        if not 0 < len(query) <= MAX_QUERY or "\n" in query:
            return None
        native = query.replace(".", ".\n")
        if not FILE_ATTRIBUTE.fullmatch(native):
            return None
        if sum(len(run.file_breaks) for run in self.runs) > MAX_BOUNDARIES:
            return None
        hits = list(islice((Match(i, a, b) for i, run in enumerate(self.runs)
                            for a, b in occurrences(run.text, native)), 2))
        if len(hits) != 1:
            return None
        hit = hits[0]
        run = self.runs[hit.run_index]
        # An adjacent attribute may itself wrap inside the supplied context.
        # Omit only proven synthetic separators, retaining native source offsets.
        breaks = set(run.file_breaks).intersection(file_break_offsets(run.text))
        if hit.start + native.index("\n") not in breaks:
            return None
        ordinary = self.views[hit.run_index]
        kept = [i for i, (a, b) in enumerate(ordinary.source_spans) if a not in breaks or b != a + 1]
        view = TextView("".join(ordinary.text[i] for i in kept), tuple(ordinary.source_spans[i] for i in kept))
        extent = self._context_extent(run, hit, view, normalized(before).text.strip(), normalized(after).text.strip())
        if extent and self._continuous_layout(run, *extent):
            return hit
        return None

    def _continuous_layout(self, run: TextRun, start: int, end: int) -> bool:
        lines = [line for line in run.lines if line.end > start and line.start < end]
        if (not lines or len(lines) != run.text.count("\n", start, end) + 1
                or any(line.block_index != lines[0].block_index or line.direction != (1., 0.)
                       or line.line_index in run.unsupported_insertion_lines for line in lines)):
            return False
        if self._graphics is None:
            self._graphics = self._load_graphics()
        if len(self._graphics) > MAX_GRAPHICS:
            return False
        previous = None
        margin = None
        for line in lines:
            glyphs = run.glyphs[max(start, line.start):min(end, line.end)]
            if not glyphs or not continuous_glyphs(glyphs):
                return False
            # Compare the body margin, allowing a hanging list marker.
            body = line.start
            tab = run.text.find("\t", body, line.end)
            if tab >= 0:
                if previous is not None:
                    return False
                body = tab + 1
                while body < line.end and run.text[body].isspace():
                    body += 1
            if body >= line.end or run.glyphs[body] is None:
                return False
            quad = run.glyphs[body].quad
            height = quad.lower_left.y - quad.upper_left.y
            if margin is not None and abs(quad.upper_left.x - margin) > .35 * height:
                return False
            margin = quad.upper_left.x
            first = glyph_midpoint(glyphs[0].quad)
            if previous is not None and (not .5 * height <= first.y - previous.y <= 1.8 * height
                                         or not clear_graphic_path(previous, first, self._graphics)):
                return False
            previous = glyph_midpoint(glyphs[-1].quad)
            if not clear_graphic_path(first, previous, self._graphics):
                return False
        return True

    def code_wrapped_candidates(self, query: str) -> list[Match]:
        if not 0 < len(query) <= MAX_QUERY or "." not in query or "\n" in query or not query.endswith(")"):
            return []
        boundaries = list(islice(((index, run, wrap) for index, run in enumerate(self.runs)
                                  for wrap in run.code_wraps), MAX_BOUNDARIES + 1))
        if len(boundaries) > MAX_BOUNDARIES:
            return []
        matches = []
        for index, run, wrap in boundaries:
            start, separator = wrap.start, wrap.separator
            split = separator - start
            end = start + len(query) + 1
            if (start > MAX_PREFIX or not 0 < split < len(query)
                    or run.text[start:separator] != query[:split] or MEMBER.match(query, split) is None
                    or run.text[separator + 1:end] != query[split:]
                    or not safe_prefix(run.text[:start])
                    or (start and word_character(run.text[start - 1]))
                    or not continuous_glyphs(run.glyphs[start:separator])
                    or not continuous_glyphs(run.glyphs[separator + 1:end])):
                continue
            if (start and run.glyphs[start - 1] == run.glyphs[start]) or (
                    end < len(run.glyphs) and run.glyphs[end] == run.glyphs[end - 1]):
                continue
            if self._graphics is None:
                self._graphics = self._load_graphics()
            if len(self._graphics) > MAX_GRAPHICS:
                return []
            # Use canonical glyph midpoints to exclude graphical barriers
            # within the selected lines and across the single omitted newline.
            edges = [glyph_midpoint(run.glyphs[i].quad) for i in (start, separator - 1, separator + 1, end - 1)]
            if all(clear_graphic_path(a, b, self._graphics) for a, b in zip(edges, edges[1:])):
                matches.append(Match(index, start, end))
        return matches

    def context_agrees(self, match: Match, before: str | None, after: str | None,
                       side: str | None = None) -> bool:
        run = self.runs[match.run_index]
        start = match.end if side == "after" else match.start
        end = match.start if side == "before" else match.end
        left = normalized(run.text[:start].rsplit(SEPARATOR, 1)[-1]).text.rstrip()
        right = normalized(run.text[end:].split(SEPARATOR, 1)[0]).text.lstrip()
        prefix = normalized(before or "").text.strip()
        suffix = normalized(after or "").text.strip()
        if prefix:
            if not left.endswith(prefix):
                left = self.context_before_repeated_label(match.run_index, start, left)
            cut = len(left) - len(prefix)
            if not left.endswith(prefix) or (cut > 0 and word_character(left[cut - 1])
                                              and word_character(prefix[0])):
                return False
        if suffix:
            if not right.startswith(suffix):
                right = self.context_after_repeated_label(match.run_index, end, right)
            cut = len(suffix)
            if not right.startswith(suffix) or (cut < len(right) and word_character(right[cut])
                                                 and word_character(suffix[-1])):
                return False
        return True

    def context_before_repeated_label(self, index: int, start: int, default: str) -> str:
        run = self.runs[index]
        if start > run.lines[0].end or SEPARATOR in run.text[:start]:
            return default
        bridge = self.repeated_label_boundary(index - 1)
        if bridge is None:
            return default
        prior, label = bridge
        if start < len(label):
            return default
        previous_text = prior.text[prior.lines[-2].start:prior.lines[-1].start]
        return normalized((previous_text + run.text[:start]).rsplit(SEPARATOR, 1)[-1]).text.rstrip()

    def context_after_repeated_label(self, index: int, end: int, default: str) -> str:
        start = self.runs[index].lines[-1].start
        if end >= start:
            return default
        bridge = self.repeated_label_boundary(index)
        if bridge is None:
            return default
        run, _label = bridge
        following = self.runs[index + 1]
        context = run.text[end:start] + following.text[:following.lines[0].end]
        return normalized(context.split(SEPARATOR, 1)[0]).text.lstrip()

    def repeated_label_boundary(self, index: int) -> tuple[TextRun, str] | None:
        if not 0 <= index < len(self.runs) - 1:
            return None
        run, following = self.runs[index:index + 2]
        if len(run.lines) < 2:
            return None
        previous_line, label_line = run.lines[-2:]
        next_line = following.lines[0]
        if (previous_line.block_index != label_line.block_index
                or label_line.block_index != next_line.block_index
                or previous_line.direction != label_line.direction
                or label_line.direction != next_line.direction):
            return None
        start = label_line.start
        label = run.text[start:]
        if (not label.endswith("\t") or not label[:-1] or SEPARATOR in label
                or any(char.isspace() for char in label[:-1])
                or run.text[previous_line.start:previous_line.end] == label
                or not following.text.startswith(label)):
            return None
        # A boundary is usable only when every opening glyph, including the
        # tab, repeats at the exact same position.
        for glyph, other in zip(run.glyphs[start:], following.glyphs[:len(label)], strict=True):
            if glyph is None or other is None or glyph.quad != other.quad:
                return None
        body = following.text[len(label):next_line.end]
        first = len(label) + len(body) - len(body.lstrip())
        if first >= next_line.end or following.glyphs[first] is None:
            return None
        prior_glyphs = [glyph for glyph in run.glyphs[previous_line.start:previous_line.end]
                        if glyph is not None and not glyph.text.isspace()]
        if not prior_glyphs:
            return None
        def left_midpoint(quad: PdfQuad) -> pymupdf.Point:
            return pymupdf.Point((quad.upper_left.x + quad.lower_left.x) / 2,
                                 (quad.upper_left.y + quad.lower_left.y) / 2)

        marker = left_midpoint(run.glyphs[start].quad)
        body_start = left_midpoint(following.glyphs[first].quad)
        previous = left_midpoint(prior_glyphs[0].quad)
        dx, dy = label_line.direction
        tab = run.glyphs[-1].quad
        # A detached body on the same baseline can belong to another column.
        height = hypot(tab.upper_right.x - tab.lower_right.x, tab.upper_right.y - tab.lower_right.y)
        gap = (body_start.x - tab.upper_right.x) * dx + (body_start.y - tab.upper_right.y) * dy
        if gap > height:
            return None
        advance = (marker.x - previous.x) * dx + (marker.y - previous.y) * dy
        last = prior_glyphs[-1].quad.upper_right
        if not 0 <= advance <= (last.x - previous.x) * dx + (last.y - previous.y) * dy:
            return None
        preceding = pymupdf.Point(previous.x + advance * dx, previous.y + advance * dy)
        if self._graphics is None:
            self._graphics = self._load_graphics()
        if (not clear_graphic_path(preceding, marker, self._graphics)
                or not clear_graphic_path(marker, body_start, self._graphics)):
            return None
        return run, label

    def geometry(self, match: Match, page_text_id: str, *, collapsed_whitespace: bool
                 ) -> tuple[tuple[TextCharacter, ...], tuple[PdfQuad, ...]]:
        run = self.runs[match.run_index]
        span = run.glyphs[match.start:match.end]
        if not span or span[0] is None or span[-1] is None:
            return (), ()
        if (match.start and run.glyphs[match.start - 1] == span[0]) or (
                match.end < len(run.glyphs) and run.glyphs[match.end] == span[-1]):
            return (), ()
        selected_text = run.text[match.start:match.end]
        # Interline whitespace collapsed by matching is not visible range content.
        layout_spaces = {i for gap in re.finditer(r"[^\S\n]*\n\s*", selected_text)
                         for i in range(gap.start(), gap.end())} if collapsed_whitespace else set()
        characters = tuple(dict.fromkeys(glyph for i, glyph in enumerate(span)
                                         if glyph is not None and i not in layout_spaces))
        if not characters:
            return (), ()
        selection = selection_from_characters(page_text_id, characters[0].index, characters[-1].index,
                                              characters, run.lines)
        if any(not self.bounds.contains(point) for quad in selection.quads for point in quad.points):
            return (), ()
        return characters, selection.quads
