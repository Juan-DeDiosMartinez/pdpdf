"""Localized presentation of file and PDF errors. Diagnostic text stays on the DTO."""

from PySide6.QtCore import QCoreApplication, QT_TRANSLATE_NOOP

from ..domain.errors import MutationError
from ..worker.protocol import ErrorInfo


_MESSAGES = {
    "NOT_FOUND": QT_TRANSLATE_NOOP("PdfErrors", "The file no longer exists."),
    "UNREADABLE": QT_TRANSLATE_NOOP("PdfErrors", "Could not read the file. Check its permissions."),
    "NOT_PDF": QT_TRANSLATE_NOOP("PdfErrors", "Select a valid PDF file."),
    "INVALID_PDF": QT_TRANSLATE_NOOP("PdfErrors", "The PDF is damaged or unsupported."),
    "ENCRYPTED": QT_TRANSLATE_NOOP("PdfErrors", "Encrypted or protected PDFs are unsupported."),
    "SOURCE_CHANGED": QT_TRANSLATE_NOOP("PdfErrors", "The file changed while opening. Try again."),
    "WORKER_FAILED": QT_TRANSLATE_NOOP("PdfErrors", "The PDF worker stopped. Close and reopen the document."),
    "OPEN_BUSY": QT_TRANSLATE_NOOP("PdfErrors", "Too many files are opening. Wait and try again."),
    "CLOSING": QT_TRANSLATE_NOOP("PdfErrors", "The document is closing. Wait before reopening it."),
    "DIRTY_CLOSE_BLOCKED": QT_TRANSLATE_NOOP("PdfErrors", "The document has unsaved changes. Closing was paused."),
    "PROTOCOL_ERROR": QT_TRANSLATE_NOOP("PdfErrors", "Could not finish opening the PDF."),
    "invalid_command": QT_TRANSLATE_NOOP("PdfErrors", "The annotation command is invalid."),
    "invalid_geometry": QT_TRANSLATE_NOOP("PdfErrors", "The annotation geometry is invalid."),
    "stale_generation": QT_TRANSLATE_NOOP("PdfErrors", "The document has changed. Try the operation again."),
    "document_not_ready": QT_TRANSLATE_NOOP("PdfErrors", "The document is not ready."),
    "unsupported_command": QT_TRANSLATE_NOOP("PdfErrors", "This command is not available yet."),
    "annotation_not_found": QT_TRANSLATE_NOOP("PdfErrors", "Annotation not found."),
    "read_only_annotation": QT_TRANSLATE_NOOP("PdfErrors", "The annotation is read-only."),
    "worker_failure": QT_TRANSLATE_NOOP("PdfErrors", "The PDF worker stopped."),
    "internal_pdf_mutation": QT_TRANSLATE_NOOP("PdfErrors", "The PDF change failed."),
    "duplicate_command": QT_TRANSLATE_NOOP("PdfErrors", "A duplicate command was rejected."),
    "backpressure": QT_TRANSLATE_NOOP("PdfErrors", "Too many operations are in progress."),
    "cancelled": QT_TRANSLATE_NOOP("PdfErrors", "Operation canceled."),
    "protocol_error": QT_TRANSLATE_NOOP("PdfErrors", "Invalid annotation response."),
    "page_out_of_range": QT_TRANSLATE_NOOP("PdfErrors", "Invalid destination page."),
    "stale_text_target": QT_TRANSLATE_NOOP("PdfErrors", "The text selection is no longer valid."),
    "text_page_too_complex": QT_TRANSLATE_NOOP("PdfErrors", "The page contains too much selectable text."),
    "text_overflow": QT_TRANSLATE_NOOP("PdfErrors", "The text does not fit in the text box."),
    "review_conflict": QT_TRANSLATE_NOOP("PdfErrors", "The target already has a correction."),
    "review_document_changed": QT_TRANSLATE_NOOP("PdfErrors", "The review document has changed."),
    "SAVE_BUSY": QT_TRANSLATE_NOOP("PdfErrors", "Wait for the save to finish before closing."),
    "DERIVE_BUSY": QT_TRANSLATE_NOOP("PdfErrors", "Wait for the file checks to finish and try again."),
    "derive_in_progress": QT_TRANSLATE_NOOP("PdfErrors", "Wait for the page operation to finish."),
    "DERIVE_TARGET_IN_USE": QT_TRANSLATE_NOOP("PdfErrors", "A destination is already open, reserved or listed twice."),
    "destination_is_source": QT_TRANSLATE_NOOP("PdfErrors", "The destination is the source PDF."),
    "destination_reserved": QT_TRANSLATE_NOOP("PdfErrors", "The file is reserved as a destination."),
    "DERIVE_DESTINATION": QT_TRANSLATE_NOOP("PdfErrors", "Choose a valid, accessible PDF destination."),
    "DERIVE_STALE_SOURCE": QT_TRANSLATE_NOOP("PdfErrors", "The PDF changed. Check the pages and try again."),
    "DERIVE_STALE_REVISION": QT_TRANSLATE_NOOP("PdfErrors", "The PDF revision changed."),
    "derive_source_revision": QT_TRANSLATE_NOOP("PdfErrors", "The source PDF revision changed."),
    "DERIVE_CANCELLED": QT_TRANSLATE_NOOP("PdfErrors", "Operation canceled."),
    "DERIVE_LIMIT": QT_TRANSLATE_NOOP("PdfErrors", "The selection or destination list is too large."),
    "DERIVE_PROTOCOL": QT_TRANSLATE_NOOP("PdfErrors", "Invalid PDF response."),
    "DERIVE_UNSUPPORTED": QT_TRANSLATE_NOOP("PdfErrors", "The structure of this PDF is unsupported for this operation."),
    "DERIVE_CONFLICT": QT_TRANSLATE_NOOP("PdfErrors", "The source or destination has changed, is invalid or is in use."),
    "DERIVE_WRITE_FAILED": QT_TRANSLATE_NOOP("PdfErrors", "Could not write to the destination. Check its permissions or choose another folder."),
    "DERIVE_INVALID_REQUEST": QT_TRANSLATE_NOOP("PdfErrors", "Invalid pages or destinations."),
    "DERIVE_FAILED": QT_TRANSLATE_NOOP("PdfErrors", "Could not write or validate the PDFs. Check the destination and available space."),
    "DERIVE_RECOVERY": QT_TRANSLATE_NOOP("PdfErrors", "Recovery or cleanup is incomplete."),
    "SAVE_TARGET_OPEN": QT_TRANSLATE_NOOP("PdfErrors", "The destination is already open in another document tab."),
    "SAVE_PROTOCOL": QT_TRANSLATE_NOOP("PdfErrors", "Invalid save response."),
    "save_generation": QT_TRANSLATE_NOOP("PdfErrors", "Invalid save generation."),
    "saved_revision": QT_TRANSLATE_NOOP("PdfErrors", "Invalid saved revision."),
    "SAVE_CONFLICT": QT_TRANSLATE_NOOP("PdfErrors", "The file changed or overwrite confirmation is required. The save was canceled."),
    "save_source_changed": QT_TRANSLATE_NOOP("PdfErrors", "The source PDF changed on disk. The save was canceled."),
    "save_destination_changed": QT_TRANSLATE_NOOP("PdfErrors", "The destination PDF changed on disk. The save was canceled."),
    "save_overwrite_required": QT_TRANSLATE_NOOP("PdfErrors", "Confirm that you want to overwrite the destination PDF."),
    "save_file_changed": QT_TRANSLATE_NOOP("PdfErrors", "The source or destination PDF changed during the save. The save was canceled."),
    "SAVE_FAILED": QT_TRANSLATE_NOOP("PdfErrors", "The save failed. Your changes are still unsaved."),
    "VIEW_GEOMETRY": QT_TRANSLATE_NOOP("PdfErrors", "The document exceeds the viewer’s size limits."),
    "search_response": QT_TRANSLATE_NOOP("PdfErrors", "Invalid search response."),
    "text_response": QT_TRANSLATE_NOOP("PdfErrors", "Invalid text selection response."),
    "review_annotation_response": QT_TRANSLATE_NOOP("PdfErrors", "The annotation outcome could not be confirmed."),
    "xfa_form": QT_TRANSLATE_NOOP("PdfErrors", "The PDF contains an XFA form. Its appearance cannot be verified."),
    "invalid_visibility": QT_TRANSLATE_NOOP("PdfErrors", "A form field has invalid visibility flags."),
    "visible_signature": QT_TRANSLATE_NOOP("PdfErrors", "A visible signature field cannot be transferred without simulating a signature in the resulting PDF."),
    "widget_appearance": QT_TRANSLATE_NOOP("PdfErrors", "The widget’s screen and print appearance cannot be preserved."),
    "widget_conversion": QT_TRANSLATE_NOOP("PdfErrors", "Converting the form would change the page’s appearance or contents."),
    "retained_signature": QT_TRANSLATE_NOOP("PdfErrors", "A digital signature is linked to content or annotations that must be preserved."),
    "multiple_actions": QT_TRANSLATE_NOOP("PdfErrors", "The PDF contains multiple navigation actions."),
    "chained_actions": QT_TRANSLATE_NOOP("PdfErrors", "The PDF contains chained navigation actions."),
    "unsupported_action": QT_TRANSLATE_NOOP("PdfErrors", "The PDF contains an unsupported navigation action."),
    "missing_link_destination": QT_TRANSLATE_NOOP("PdfErrors", "An internal link is missing its destination."),
    "unresolved_destination": QT_TRANSLATE_NOOP("PdfErrors", "The PDF contains an unresolved internal destination."),
    "invalid_annotations": QT_TRANSLATE_NOOP("PdfErrors", "A page has an invalid annotation list."),
    "shared_annotation": QT_TRANSLATE_NOOP("PdfErrors", "An annotation cannot be assigned to a single page."),
    "invalid_comment_link": QT_TRANSLATE_NOOP("PdfErrors", "An annotation refers to an invalid comment or pop-up."),
    "split_annotation_group": QT_TRANSLATE_NOOP("PdfErrors", "The selection would separate an annotation from its correction, rationale or associated pop-up."),
    "invalid_references": QT_TRANSLATE_NOOP("PdfErrors", "A resource, annotation, print structure or layer refers to excluded or invalid objects."),
    "different_pages": QT_TRANSLATE_NOOP("PdfErrors", "The resulting PDF does not match the selected pages and annotations."),
    "excluded_page_data": QT_TRANSLATE_NOOP("PdfErrors", "The resulting PDF still contains data from an excluded page."),
    "protected_pdf": QT_TRANSLATE_NOOP("PdfErrors", "The PDF is encrypted or protected."),
    "cannot_reopen": QT_TRANSLATE_NOOP("PdfErrors", "The resulting PDF cannot be reopened correctly or contains invalid references."),
}


def error_text(error: ErrorInfo | MutationError) -> str:
    if isinstance(error, ErrorInfo):
        reason, paths = error.reason, error.recovery_paths
    else:
        reason, paths = None, ()
    # Old responses and unknown reasons still have a safe, localized code fallback.
    source = _MESSAGES.get(reason) if reason is not None else None
    if source is None:
        source = _MESSAGES.get(error.code)
    if source is None:
        message = QCoreApplication.translate("PdfErrors", "The PDF operation failed.")
    else:
        message = QCoreApplication.translate("PdfErrors", source)
    if paths:
        message = QCoreApplication.translate("PdfErrors", "{message}\nRecovery copies: {paths}").format(
            message=message, paths="; ".join(paths))
    return message
