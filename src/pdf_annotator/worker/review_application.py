"""Snapshot proof, live reconfirmation and one-use mutation authorization."""

from dataclasses import asdict, dataclass, replace
from hashlib import sha256
import hmac
from secrets import token_bytes
from typing import Any, Callable

import pymupdf

from ..domain.annotation_commands import AnnotationCommand, CommandContext, CommandSource
from ..domain.annotation_models import AnnotationModel, AnnotationOwnership
from ..domain.errors import DomainValidationError, MutationErrorCode
from ..domain.identifiers import AnnotationId, new_command_id
from ..domain.kinds import AnnotationKind
from ..domain.serialization import canonical_json, command_to_payload
from ..domain.targets import TextInsertionTarget, TextRangeTarget
from ..services.review_contract.corrections import validate_item
from ..util.paths import FileIdentity, identify_file
from .managed_corrections import collect_managed
from .review_localization import Localization, localize_document, localize_item, page_comment_positions
from .review_localization_text import PageMatcher
from .review_snapshot import ReviewError, ReviewSnapshotStore
from .review_targets import localized_command
from .text_service import WorkerTextService


MAX_RANGE_PROOFS = 128
OPERATIONS = {"replace": AnnotationKind.REPLACE_TEXT, "delete": AnnotationKind.DELETE_TEXT,
              "insert": AnnotationKind.INSERT_TEXT, "comment": AnnotationKind.STICKY_NOTE}


def _signature(page: Any) -> str:
    geometry = (tuple(page.rect), tuple(page.mediabox), tuple(page.cropbox), page.rotation)
    digest = sha256(repr(geometry).encode())
    for xref in page.get_contents():
        digest.update(sha256(page.parent.xref_stream(xref)).digest())
    return digest.hexdigest()


def _unchanged(identity: FileIdentity) -> bool:
    try:
        return identify_file(identity.canonical_path) == identity
    except (ValueError, OSError):
        return False


def _quad_rect(quad):
    return pymupdf.Quad(*[(point.x, point.y) for point in
                         (quad.upper_left, quad.upper_right, quad.lower_left, quad.lower_right)]).rect


def _target_conflict(left: Any, right: Any) -> bool:
    if isinstance(left, TextInsertionTarget) and isinstance(right, TextInsertionTarget):
        return left.anchor == right.anchor and left.boundary_top == right.boundary_top
    if isinstance(left, TextRangeTarget) and isinstance(right, TextInsertionTarget):
        return _target_conflict(right, left)

    if isinstance(left, TextInsertionTarget) and isinstance(right, TextRangeTarget):
        top = left.boundary_top or left.anchor
        y = (left.anchor.y + top.y) / 2
        return any(bounds.x0 < left.anchor.x < bounds.x1 and bounds.y0 < y < bounds.y1
                   for bounds in map(_quad_rect, right.quads))
    return (isinstance(left, TextRangeTarget) and isinstance(right, TextRangeTarget)
            and any(_quad_rect(a).intersects(_quad_rect(b)) for a in left.quads for b in right.quads))


def _row_conflict(x: pymupdf.Rect, y: pymupdf.Rect, protected: bool) -> bool:
    # Separate, proven rows can share ascender/descent space only.
    return x.intersects(y) and (protected or x.y0 <= (y.y0 + y.y1) / 2 <= x.y1
                                or y.y0 <= (x.y0 + x.y1) / 2 <= y.y1)


@dataclass(frozen=True)
class _RangeProof:
    target: TextRangeTarget
    run: int
    block: int
    start: int
    end: int
    rows: tuple[int, ...]

    def conflict(self, prior: "_RangeProof") -> bool | None:
        a, b = self.target, prior.target
        if (self.run != prior.run or self.block != prior.block
                or a.snapshot_id != b.snapshot_id or a.snapshot_id is None):
            return None
        # Run offsets are half-open, worker character indices inclusive.
        if (max(self.start, prior.start) < min(self.end, prior.end)
                or max(a.start_char_index, b.start_char_index) <= min(a.end_char_index, b.end_char_index)):
            return True
        return any(_row_conflict(_quad_rect(x), _quad_rect(y), abs(i - j) != 1)
                   for i, x in zip(self.rows, a.quads, strict=True)
                   for j, y in zip(prior.rows, b.quads, strict=True))


class ReviewApplicationWorker:
    """Lives in the PDF process. One-use permits and bounded evidence for the current review page."""

    def __init__(self, snapshots: ReviewSnapshotStore) -> None:
        self._snapshots = snapshots
        self._key = token_bytes(32)
        self._range_scope = None
        self._ranges: dict[str, _RangeProof] = {}
        self._authorized: AnnotationCommand | None = None
        self._guard: Callable[[], None] | None = None
        self._compare_ranges: Callable[[AnnotationModel], bool | None] | None = None

    def _base(self, data: dict, *, confirmed: bool = False) -> tuple:
        keys = {"snapshot_id", "job_id", "annotation_id", "proposal"}
        if confirmed:
            keys |= {"location", "seal", "command_id"}
        if set(data) != keys:
            raise ReviewError("REVIEW_INVALID_REQUEST", "Richiesta di applicazione non valida.")
        snapshot = self._snapshots.checked_snapshot(data["snapshot_id"])
        annotation_id = AnnotationId(data["annotation_id"])
        AnnotationId(data["job_id"])
        proposal = data["proposal"]
        page = proposal["page_index"]
        validate_item(proposal, 0, snapshot.page_count - 1)
        return snapshot, annotation_id, proposal, page

    def _seal(self, data: dict, location: dict) -> str:
        fields = {key: data[key] for key in ("snapshot_id", "job_id", "annotation_id", "proposal")}
        return hmac.new(self._key, canonical_json({**fields, "location": location}).encode(),
                        "sha256").hexdigest()

    def localize(self, data: dict) -> dict:
        snapshot, _annotation_id, proposal, number = self._base(data)
        with pymupdf.open(snapshot.path) as frozen:
            if frozen.page_count != snapshot.page_count or frozen.is_repaired:
                raise ReviewError("REVIEW_SNAPSHOT_CHANGED", "Snapshot non valido.")
            page = frozen[number]
            proof = {"page_digest": _signature(page),
                     "localization": asdict(localize_document(frozen, [proposal], base_only=True)[0])}
        self._snapshots.checked_snapshot(snapshot.snapshot_id)
        return {"location": proof, "seal": self._seal(data, proof)}

    def confirm(self, data: dict, service: WorkerTextService, identity: FileIdentity) -> dict:
        self._clear_permit()
        snapshot, annotation_id, proposal, number = self._base(data, confirmed=True)
        proof = data["location"]
        if not hmac.compare_digest(data["seal"], self._seal(data, proof)):
            raise ReviewError("REVIEW_INVALID_PROOF", "Prova di localizzazione non valida.")
        if snapshot.document_id != service.document_id or not _unchanged(identity):
            raise ReviewError("REVIEW_SOURCE_CHANGED", "Il documento della revisione è cambiato.")
        if snapshot.page_count != service.document.page_count:
            raise ReviewError("REVIEW_SOURCE_CHANGED", "Il numero di pagine è cambiato.")
        page = service.document[number]
        if _signature(page) != proof["page_digest"]:
            return {"status": "target_changed", "reason": "base_page_changed"}

        historical = Localization(**proof["localization"])
        matcher = PageMatcher.for_page(page, base_only=True)
        live = localize_item(0, proposal, matcher, new_command_id())
        if proposal["operation"] == "comment" and (historical.status == "page_fallback" or live != historical):
            live = replace(historical, status="page_fallback",
                           comment_position=page_comment_positions(page, 1, avoid_notes=True)[0])
        elif live != historical:
            return {"status": "ambiguous" if live.status == "ambiguous" else "target_changed",
                    "reason": live.reason or "snapshot_target_mismatch"}

        context = CommandContext(data["command_id"], service.document_id, service.generation,
                                 CommandSource.AI, review_snapshot_id=snapshot.snapshot_id)
        index = None
        characters = ()
        if live.operation != "comment":
            index = service.page_index(number)
            characters = tuple(char for i in range(len(index.chunks))
                               for char in service.chunk(number, index.page_text_id, i).characters)
        self._authorized = localized_command(service, context, annotation_id, live, proposal,
                                             matcher, index, characters, match_block=False)
        target = self._authorized.target
        if isinstance(target, TextRangeTarget):
            self._bind_range(target, context, annotation_id, live, matcher, data["job_id"], proof["page_digest"])
        return {"status": "confirmed", "command": command_to_payload(self._authorized),
                "live_status": live.status}

    def _bind_range(self, target: TextRangeTarget, context: CommandContext, annotation_id: AnnotationId,
                    live: Localization, matcher: PageMatcher, job_id: str, digest: str) -> None:
        scope = (context.review_snapshot_id, job_id, context.document_generation, target.page_index, digest)
        if scope != self._range_scope:
            self._ranges.clear()
            self._range_scope = scope
        source = live.source_range
        run = matcher.runs[source["run_index"]]
        lines = [line for line in run.lines
                 if line.start < source["end_exclusive"] and line.end > source["start"]]
        if (len(lines) == len(target.quads) and len({line.block_index for line in lines}) == 1
                and all(line.direction == (1., 0.) and line.line_index not in run.unsupported_insertion_lines
                        for line in lines)):
            current = _RangeProof(target, source["run_index"], lines[0].block_index,
                                  source["start"], source["end_exclusive"],
                                  tuple(line.line_index for line in lines))

            def compare(other: AnnotationModel) -> bool | None:
                prior = self._ranges.get(other.annotation_id.value)
                if (prior is None or other.ownership != AnnotationOwnership.CREATED_BY_APP
                        or other.source != CommandSource.AI or other.document_id != context.document_id
                        or other.document_generation != context.document_generation or other.target != prior.target):
                    return None
                return current.conflict(prior)

            self._compare_ranges = compare
            # A proof alone grants nothing. Authorization also requires the
            # adapter's actual model with the identical worker-issued target.
            self._ranges[annotation_id.value] = current
            if len(self._ranges) > MAX_RANGE_PROOFS:
                del self._ranges[next(iter(self._ranges))]

    def authorize(self, command: AnnotationCommand, adapter: Any, identity: FileIdentity) -> None:
        if self._authorized != command:
            raise DomainValidationError(MutationErrorCode.STALE_TEXT_TARGET)
        guard = self._guard
        compare_ranges = self._compare_ranges
        self._clear_permit()
        try:
            self._snapshots.checked_snapshot(command.context.review_snapshot_id)
        except ReviewError:
            raise DomainValidationError(MutationErrorCode.REVIEW_DOCUMENT_CHANGED) from None
        if not _unchanged(identity):
            raise DomainValidationError(MutationErrorCode.REVIEW_DOCUMENT_CHANGED)
        if guard is not None:
            guard()
        if adapter.review_owned(command.annotation_id.value) is not None:
            raise DomainValidationError(MutationErrorCode.DUPLICATE_COMMAND)
        if isinstance(command.target, (TextRangeTarget, TextInsertionTarget)):
            for other in adapter.review_editorial_on_page(command.target.page_index):
                conflict = compare_ranges(other) if compare_ranges is not None else None
                if conflict is None:
                    conflict = _target_conflict(command.target, other.target)
                if conflict:
                    raise DomainValidationError(MutationErrorCode.REVIEW_CONFLICT)

    def lookup(self, data: dict, service: WorkerTextService, adapter: Any, identity: FileIdentity) -> dict:
        if not _unchanged(identity) or set(data) != {"annotation_id", "page_index", "operation"}:
            raise ReviewError("REVIEW_SOURCE_CHANGED", "Il documento della revisione è cambiato.")
        annotation_id = AnnotationId(data["annotation_id"]).value
        page = service.document[data["page_index"]]
        roots = [xref for xref, _kind, name in page.annot_xrefs() if name == annotation_id]
        model = adapter.review_owned(annotation_id)
        if len(roots) != 1 or model is None or model.page_index != page.number or (
                model.kind != OPERATIONS[data["operation"]] or model.source != CommandSource.AI):
            return {}
        root = roots[0]
        if model.kind == AnnotationKind.STICKY_NOTE:
            note = page.load_annot(root)
            if (service.document.xref_get_key(root, "Subtype")[1] != "/Text"
                    or note.info["content"] != model.text or not note.has_popup):
                return {}
            others = (note.popup_xref,)
        else:
            group = collect_managed(service.document, page.number, root)
            others = tuple(xref for xref in group.components if xref != root)
        return {"pdf_nm": annotation_id, "xref": root, "associated_xrefs": others}

    def permit(self, command: AnnotationCommand, guard: Callable[[], None],
               compare_ranges: Callable[[AnnotationModel], bool | None] | None = None) -> None:
        self._authorized = command
        self._guard = guard
        self._compare_ranges = compare_ranges

    def clear(self) -> None:
        self._ranges.clear()
        self._range_scope = None
        self._clear_permit()

    def _clear_permit(self) -> None:
        self._authorized = None
        self._guard = None
        self._compare_ranges = None
