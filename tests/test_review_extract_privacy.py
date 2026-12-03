from base64 import b64decode
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
from threading import Event

import pytest

from pdf_annotator.domain.annotation_commands import CommandContext, CreateReplaceText
from pdf_annotator.domain.editorial_metadata import EditorialMetadata
from pdf_annotator.worker.protocol import Operation

from .conftest import wait_until
from .m10_probe import range_target
from .m21_review_fixtures import proposal
from .test_review_application import _outcomes, _run, scheduler
from .test_review_jobs import MockTransport, success
from .test_save_m15 import _opened, manager, submit


def fixture(operation, *args):
    subprocess.run([sys.executable, "-m", "tests.m37_review_privacy_fixture", operation, *map(str, args)],
                   check=True, timeout=30)


def test_sanitized_pdf_in_provider_payload_keeps_native_review(tmp_path, manager, scheduler):
    source = tmp_path / "source.pdf"
    fixture("make", source, "normal")
    original = source.read_bytes()
    assert b"ACCESSORY_PRIOR_REVISION" in original and original.count(b"\nstartxref") == 2
    original_hash = sha256(original).hexdigest()
    session = _opened(manager, source)
    previous = CreateReplaceText(
        CommandContext.create(session.document_id, session.document_generation),
        range_target(session, "preesistente", page_index=2), "confermata",
        metadata=EditorialMetadata(reason="Motivazione preesistente"),
    )
    submit(manager, previous)
    assert session.dirty and session.saved_revision == 0
    ready, inspected = Event(), Event()

    def respond(*_):
        ready.set()
        assert inspected.wait(25), "The payload was not inspected"
        return success([proposal("nuova", page=2)])

    transport = MockTransport(respond)
    job = manager.review_application.start(scheduler, session.document_id, transport, project="test", first=2, last=2)
    try:
        wait_until(ready.is_set, timeout=25)
        first, last, request = transport.calls[0]
        assert (first, last) == (2, 2)
        mapping, uploaded = request["input"][0]["content"]
        assert "1 → 1 (context), 2 → 2 (target), 3 → 3 (context)" in mapping["text"]
        assert uploaded["type"] == "input_file" and uploaded["filename"] == "pages.pdf"
        header, encoded = uploaded["file_data"].split(",", 1)
        assert header == "data:application/pdf;base64"
        payload = tmp_path / "payload.pdf"
        payload.write_bytes(b64decode(encoded, validate=True))
        snapshot = Path(job.snapshot.path)
        original_snapshot = job.snapshot.sha256
        # A separate PDF process compares the exact transmitted bytes to the immutable snapshot.
        fixture("verify", snapshot, payload, previous.annotation_id.value)
        assert sha256(snapshot.read_bytes()).hexdigest() == original_snapshot
        assert sha256(source.read_bytes()).hexdigest() == original_hash
    finally:
        inspected.set()
    report = _run(job)
    row, = _outcomes(job)
    assert report["status"] == "completed" and report["application"]["applied"] == 1, report
    assert row["status"] == "applied" and row["live_status"] == "text_exact" and row["page_index"] == 2
    assert row["localization"]["matched_text"] == "nuova"
    assert sha256(source.read_bytes()).hexdigest() == original_hash
    assert job.snapshot is None and not snapshot.exists()


@pytest.mark.parametrize("reason", ["missing-appearance", "shared-attachment"])
def test_unsafe_extract_does_not_send(tmp_path, manager, scheduler, reason):
    source = tmp_path / "source.pdf"
    fixture("make", source, reason)
    original_hash = sha256(source.read_bytes()).hexdigest()
    session = _opened(manager, source)
    transport = MockTransport(lambda *_: pytest.fail("Unsafe PDF reached the transport"))
    job = scheduler.start(session.worker, transport, project="test", first=2, last=2)
    report = _run(job)
    assert report["status"] == "failed" and report["completed_pages"] == report["attempts"] == 0
    assert report["batches"][0]["error"] == "REVIEW_EXTRACT_PRIVACY_FAILED"
    assert not transport.calls and session.worker.completed_counts.get(Operation.REVIEW_EXTRACT) == 1
    assert not list(Path(job.snapshot.path).parent.glob("extract-*.pdf"))
    assert sha256(source.read_bytes()).hexdigest() == original_hash
