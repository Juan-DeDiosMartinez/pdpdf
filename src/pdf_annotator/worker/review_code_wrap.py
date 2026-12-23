"""Local typographic evidence for line wraps in code and file attributes."""

import re
from collections.abc import Iterator
from dataclasses import dataclass
from itertools import islice


IDENTIFIER = r"[A-Za-z_][A-Za-z_0-9]*"
RECEIVER = re.compile(rf"(?:{IDENTIFIER}\.)+")
MEMBER = re.compile(rf"({IDENTIFIER})\(")
UNSAFE_PREFIX = re.compile(r'''["'`#“”‘]|//|/\*|\*/|<!--|--''')
PAIRED_PROSE_QUOTES = re.compile(r"“[^“”\n]*”|‘[^‘’\n]*’")

MAX_QUERY = 256
MAX_BOUNDARIES = 64
MAX_PREFIX = 4096
MAX_GRAPHICS = 4096

# Only quoted local basenames. A dot in prose or in a URL is not evidence.
FILE_ATTRIBUTE = re.compile(
    r"""(?<!\S)(?:href|src)=(?P<opening>["'“”])[A-Za-z0-9_][A-Za-z0-9_-]*\."""
    r"""(?P<separator>\n)(?:html?|jpe?g|png|gif|svg|pdf)(?P<closing>["'”])""")


def file_break_offsets(text: str) -> Iterator[int]:
    for match in FILE_ATTRIBUTE.finditer(text):
        # Preserve even a typographically incorrect right quote at both ends.
        opening = match["opening"]
        if match["closing"] == ("”" if opening == "“" else opening):
            yield match.start("separator")


def file_separator(previous: dict, current: dict) -> bool:
    left, right = previous["spans"][-1], current["spans"][0]
    if not left.get("font") or any(left[k] != right[k] for k in ("font", "size", "color", "flags")):
        return False
    x, y = previous["spans"][0]["chars"][0]["origin"]
    next_x, next_y = right["chars"][0]["origin"]
    size = left["size"]
    return (abs(next_x - x) <= .35 * size and size <= next_y - y <= 1.5 * size
            and not previous["spans"][0]["chars"][0]["c"].isspace())


@dataclass(frozen=True)
class CodeWrap:
    start: int
    separator: int


def fixed_pitch(characters: list[dict]) -> float | None:
    if len(characters) < 3:
        return None
    x0, _, x1, _ = characters[0]["bbox"]
    pitch = x1 - x0
    if pitch <= 0:
        return None
    tolerance = .025 * pitch
    for i, record in enumerate(characters):
        x, _, right, _ = record["bbox"]
        if abs(right - x - pitch) > tolerance:
            return None
        if i and abs(x - characters[i - 1]["bbox"][2]) > tolerance:
            return None
    return pitch


def member_call_wrap(previous: dict, current: dict, separator: int) -> CodeWrap | None:
    """Check one already contiguous pair in the same native text block."""
    if (previous["wmode"] or current["wmode"]
            or tuple(previous["dir"]) != (1., 0.) or tuple(current["dir"]) != (1., 0.)):
        return None
    left, right = previous["spans"][-1], current["spans"][0]
    if any(left.get(key) != right.get(key) for key in ("font", "size", "color", "flags")) or not left.get("font"):
        return None
    if len(left["chars"]) > MAX_QUERY:
        return None
    receiver = "".join(char["c"] for char in left["chars"])
    if not RECEIVER.fullmatch(receiver):
        return None
    tail = "".join(char["c"] for char in islice(
        (char for span in current["spans"] for char in span["chars"]), MAX_QUERY))
    member = MEMBER.match(tail)
    if member is None or len(member[1]) > len(right["chars"]):
        return None
    left_pitch = fixed_pitch(left["chars"])
    right_pitch = fixed_pitch(right["chars"][:len(member[1])])
    if left_pitch is None or right_pitch is None or abs(left_pitch - right_pitch) > .025 * left_pitch:
        return None
    first = previous["spans"][0]["chars"][0]
    following = right["chars"][0]
    x, y = first["origin"]
    next_x, next_y = following["origin"]
    size = left["size"]
    if first["c"].isspace() or not size <= next_y - y <= 1.5 * size or abs(next_x - x) > .35 * size:
        return None
    if len(previous["spans"]) > 1:
        prefix_span = previous["spans"][-2]
        # A mixed line needs a genuine style transition at a word boundary.
        if prefix_span.get("font") == left["font"] or not prefix_span["chars"][-1]["c"].isspace():
            return None
    return CodeWrap(separator - len(receiver), separator)


def safe_prefix(prefix: str) -> bool:
    # Treat uncertain quoting or comment syntax as a barrier. Paired
    # typographic quotations in the surrounding prose are common.
    return UNSAFE_PREFIX.search(PAIRED_PROSE_QUOTES.sub("", prefix)) is None
