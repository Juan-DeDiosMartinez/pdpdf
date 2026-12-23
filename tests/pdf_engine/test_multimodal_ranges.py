"""Offline localization and authorization in the PDF-owning test process."""

from dataclasses import replace
from types import SimpleNamespace
from uuid import uuid4

import pymupdf
import pytest

from pdf_annotator.domain.annotation_commands import CommandSource
from pdf_annotator.domain.annotation_models import AnnotationModel, AnnotationOwnership
from pdf_annotator.domain.errors import DomainValidationError, MutationErrorCode
from pdf_annotator.domain.geometry import PageBounds
from pdf_annotator.domain.kinds import AnnotationKind
from pdf_annotator.domain.serialization import command_from_payload
from pdf_annotator.util.paths import identify_file
from pdf_annotator.worker.review_application import MAX_RANGE_PROOFS, ReviewApplicationWorker, _target_conflict
from pdf_annotator.worker.review_localization import localize_item
from pdf_annotator.worker.review_localization_text import PageMatcher, build_run
from pdf_annotator.worker.review_snapshot import ReviewSnapshotStore
from pdf_annotator.worker.text_service import WorkerTextService
from tests.m21_review_fixtures import proposal, raw_review_line


def test_file_wrap_requires_local_attribute_and_continuous_bilateral_context():
    bounds = PageBounds(800, 400)
    first, second = 'href=”index.html”', 'src=”image.jpg”'

    def run(left='See href=”index.', right='html” or src=”image.', *, x=40, block=0, font="Body"):
        return build_run([(0, raw_review_line(100, ("Body", left))),
                          (block, raw_review_line(113, (font, right), x=x)),
                          (block, raw_review_line(126, ("Body", "jpg” here")))], bounds)

    def locate(*runs, query=first, before="See", after="or src=", graphics=(), operation="replace"):
        item = proposal(query, operation=operation)
        item.update(context_before=before, context_after=after)
        return localize_item(0, item, PageMatcher(runs, bounds, graphics=lambda: graphics), uuid4().hex)

    source = run()
    for hit, query in [(locate(source), first),
                       (locate(source, query=second, before=first + " or", after="here", operation="delete"), second)]:
        assert hit.applicable and hit.candidate_count == hit.context_match_count == 1
        assert hit.matched_text == query.replace(".", ".\n") and len(hit.quads) == 2
        start = source.text.index(hit.matched_text)
        assert hit.source_range == {"run_index": 0, "start": start, "end_exclusive": start + len(query) + 1}

    for invalid in [run(x=300), run(block=1), run(font="Other"), run(left='See href=”index. '),
                    run(right=' html” or src=”image.'), run(left='See href=”index .')]:
        assert not locate(invalid).applicable
    for query in ["Done.Next", "index.html", 'href=”https://host/index.html”', 'src=”image.xyz”']:
        left, right = query.rsplit(".", 1)
        assert not locate(run("See " + left + ".", right + " or src="), query=query).applicable
    assert not locate(source, source).applicable
    assert not locate(source, before=None).applicable
    assert not locate(source, after="wrong").applicable
    assert not locate(source, operation="comment").applicable
    assert not locate(source, graphics=[pymupdf.Rect(0, 102, 300, 103)]).applicable


def test_multimodal_only_proven_neighboring_ranges_can_share_quad_edges(tmp_path):
    path = tmp_path / "rows.pdf"
    with pymupdf.open() as pdf:
        page = pdf.new_page()
        page.insert_text((40, 100), "Upper words", fontsize=10)
        page.insert_text((40, 113.572), "Lower words", fontsize=10)
        pdf.save(path)

    identity = identify_file(str(path))
    snapshots = ReviewSnapshotStore(tmp_path)
    engine = ReviewApplicationWorker(snapshots)
    job = uuid4().hex
    others = []
    adapter = SimpleNamespace(review_owned=lambda _: None, review_editorial_on_page=lambda _: others)
    with pymupdf.open(path) as doc:
        service = WorkerTextService("doc", 1, doc)
        snapshots.capture(doc, "doc", 1, 0, identity)

        def confirm(text, *, insert=False, job_id=job):
            item = proposal(text, operation="insert" if insert else "delete", side="after")
            data = dict(snapshot_id=snapshots.snapshot.snapshot_id, job_id=job_id,
                        annotation_id=uuid4().hex, proposal=item)
            proof = engine.localize(data)
            result = engine.confirm(dict(data, **proof, command_id=uuid4().hex), service, identity)
            return command_from_payload(result["command"])

        def blocked(command):
            with pytest.raises(DomainValidationError) as error:
                engine.authorize(command, adapter, identity)
            assert error.value.code == MutationErrorCode.REVIEW_CONFLICT

        upper = confirm("Upper words")
        engine.authorize(upper, adapter, identity)
        model = AnnotationModel(upper.annotation_id, "doc", 1, AnnotationKind.DELETE_TEXT, upper.target,
                                None, None, AnnotationOwnership.CREATED_BY_APP, CommandSource.AI)
        others.append(model)
        lower = confirm("Lower words")
        assert _target_conflict(upper.target, lower.target)
        assert (upper.target.quads[0].lower_left.y - lower.target.quads[0].upper_left.y
                == pytest.approx(.168, abs=.001))
        engine.authorize(lower, adapter, identity)
        blocked(confirm("Upper"))
        blocked(confirm("Upper", insert=True))
        for changed in [replace(model, ownership=AnnotationOwnership.EXTERNAL_READ_ONLY, source=None),
                        replace(model, document_generation=2),
                        replace(model, target=replace(model.target, target_id=uuid4().hex))]:
            others[:] = [changed]
            blocked(confirm("Lower words"))
        others[:] = [model]
        for _ in range(MAX_RANGE_PROOFS):
            confirm("Lower words")
        assert len(engine._ranges) == MAX_RANGE_PROOFS
        blocked(confirm("Lower words"))
        engine.clear()
        assert not engine._ranges
        others.clear()
        upper = confirm("Upper words")
        engine.authorize(upper, adapter, identity)
        others.append(replace(model, annotation_id=upper.annotation_id, target=upper.target))
        blocked(confirm("Lower words", job_id=uuid4().hex))
        others.clear()
        upper = confirm("Upper words")
        engine.authorize(upper, adapter, identity)
        others.append(replace(model, annotation_id=upper.annotation_id, target=upper.target))
        snapshots.release(snapshots.snapshot.snapshot_id)
        snapshots.capture(doc, "doc", 1, 1, identity)
        blocked(confirm("Lower words"))
        snapshots.release(snapshots.snapshot.snapshot_id)
