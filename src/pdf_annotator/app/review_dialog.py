"""Non-modal controls and monitor for one explicitly selected review session."""

from decimal import Decimal
from pathlib import Path

from PySide6.QtCore import QSignalBlocker, QSize, QT_TRANSLATE_NOOP, Qt, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDialog, QFormLayout, QHBoxLayout, QLabel, QLayout, QLineEdit,
                               QListWidget, QListWidgetItem, QPlainTextEdit, QPushButton, QSpinBox,
                               QToolButton, QVBoxLayout, QWidget)

from ..services.review_contract.metrics import DEFAULT_MODEL, SOL_MODEL, TERRA_MODEL
from ..services.review_contract.prompt_profiles import DEFAULT_PROMPT_PROFILE, PROMPT_PROFILES, TEXTUAL_PROMPT_PROFILE
from .document_session import Lifecycle
from .localization import LANGUAGES, number, presentation_locale
from .review_controller import ReviewController
from .theme import COLORS
from .ui_chrome import icon


MODEL_NAMES = {SOL_MODEL: "GPT-6.1 Sol", TERRA_MODEL: "GPT-6.1 Terra"}
JOB_STATES = {
    "completed": QT_TRANSLATE_NOOP("ReviewDialog", "Completed"),
    "partial": QT_TRANSLATE_NOOP("ReviewDialog", "Partially completed"),
    "suspended": QT_TRANSLATE_NOOP("ReviewDialog", "Suspended"),
    "interrupted": QT_TRANSLATE_NOOP("ReviewDialog", "Interrupted"),
    "failed": QT_TRANSLATE_NOOP("ReviewDialog", "Error"),
}
DIAGNOSTICS = {
    "invalid_review_settings": QT_TRANSLATE_NOOP("ReviewDialog", "Invalid review model or profile."),
    "application_resume_failed": QT_TRANSLATE_NOOP("ReviewDialog", "Could not resume applying annotations in this tab."),
    "launch_tab_unavailable": QT_TRANSLATE_NOOP("ReviewDialog", "The document tab is unavailable for starting the review."),
    "review_launch_failed": QT_TRANSLATE_NOOP("ReviewDialog", "Could not start the review with the current settings."),
    "authentication_failed": QT_TRANSLATE_NOOP("ReviewDialog", "OpenAI rejected the API key."),
    "quota_exhausted": QT_TRANSLATE_NOOP("ReviewDialog", "The OpenAI quota or credit has been exhausted."),
    "permission_denied": QT_TRANSLATE_NOOP("ReviewDialog", "Insufficient OpenAI permissions."),
    "model_unavailable": QT_TRANSLATE_NOOP("ReviewDialog", "The OpenAI model is unavailable for this project."),
    "persistence_failed": QT_TRANSLATE_NOOP("ReviewDialog", "Could not update the local archive."),
    "review_recovery_unavailable": QT_TRANSLATE_NOOP("ReviewDialog", "Could not rebuild the report from the saved results."),
    "worker_unavailable": QT_TRANSLATE_NOOP("ReviewDialog", "The PDF worker is unavailable."),
    "REVIEW_EXTRACT_PRIVACY_FAILED": QT_TRANSLATE_NOOP("ReviewDialog", "Could not safely remove auxiliary data from the PDF extract."),
    "response_incomplete": QT_TRANSLATE_NOOP("ReviewDialog", "The model response was incomplete."),
    "response_refused": QT_TRANSLATE_NOOP("ReviewDialog", "The model declined the request."),
    "invalid_proposal_json": QT_TRANSLATE_NOOP("ReviewDialog", "The model returned invalid JSON."),
    "invalid_proposal_envelope": QT_TRANSLATE_NOOP("ReviewDialog", "The response is missing the required proposals array."),
    "batch_proposal_limit": QT_TRANSLATE_NOOP("ReviewDialog", "The batch proposal limit was exceeded."),
    "session_proposal_limit": QT_TRANSLATE_NOOP("ReviewDialog", "The session proposal or size limit was reached."),
    "proposal_size_limit": QT_TRANSLATE_NOOP("ReviewDialog", "The response exceeds the size limit."),
    "connection_timeout": QT_TRANSLATE_NOOP("ReviewDialog", "The connection timed out."),
    "remote_outcome_unknown": QT_TRANSLATE_NOOP("ReviewDialog", "The provider did not confirm the outcome of the request."),
    "model_context_exceeded": QT_TRANSLATE_NOOP("ReviewDialog", "The input and expected response exceed the model’s context window."),
}
BATCH_STATES = {
    "failed": QT_TRANSLATE_NOOP("ReviewDialog", "Failed"),
    "uncertain": QT_TRANSLATE_NOOP("ReviewDialog", "API outcome uncertain"),
    "cancelled": QT_TRANSLATE_NOOP("ReviewDialog", "Canceled"),
    "too_large": QT_TRANSLATE_NOOP("ReviewDialog", "Extract too large"),
    "not_reviewed": QT_TRANSLATE_NOOP("ReviewDialog", "Not reviewed"),
}
TEXTUAL_PHASES = {
    "textual_preparation": QT_TRANSLATE_NOOP("ReviewDialog", "Preparing text and generating batches…"),
    "textual_batches": QT_TRANSLATE_NOOP("ReviewDialog", "Reviewing batches…"),
    "textual_localization": QT_TRANSLATE_NOOP("ReviewDialog", "Locating and planning corrections…"),
}
CREDENTIAL_STATES = {
    "unchecked": QT_TRANSLATE_NOOP("ReviewDialog", "API key status unavailable."),
    "vault": QT_TRANSLATE_NOOP("ReviewDialog", "API key set in Windows."),
    "environment": QT_TRANSLATE_NOOP("ReviewDialog", "API key available from the OPENAI_API_KEY development variable."),
    "missing": QT_TRANSLATE_NOOP("ReviewDialog", "Set an API key to start a review."),
    "error": QT_TRANSLATE_NOOP("ReviewDialog", "API key unavailable."),
}
CREDENTIAL_ERRORS = {
    "invalid_key": QT_TRANSLATE_NOOP("ReviewDialog", "Invalid key. Enter the key without internal spaces."),
    "vault_write_failed": QT_TRANSLATE_NOOP("ReviewDialog", "Could not save the key in Windows."),
    "vault_delete_failed": QT_TRANSLATE_NOOP("ReviewDialog", "Could not delete the key from Windows."),
}


class ReviewDialog(QDialog):
    def __init__(self, controller: ReviewController, parent: QWidget, *, interface_language: str) -> None:
        # On Windows an owned window stays above its owner in the z-order.
        # MainWindow retains this widget and closes it during shutdown.
        super().__init__(None, Qt.WindowType.Window | Qt.WindowType.WindowTitleHint
                         | Qt.WindowType.WindowSystemMenuHint | Qt.WindowType.WindowMinimizeButtonHint
                         | Qt.WindowType.WindowCloseButtonHint)
        parent.destroyed.connect(self.deleteLater)
        self.setAttribute(Qt.WidgetAttribute.WA_QuitOnClose, False)
        self.controller = controller
        self._interface_language = interface_language
        self.document_id: str | None = None
        self._listed_report: dict | None = None
        self.setWindowTitle(self.tr("AI Review"))
        self.setFont(parent.font())
        self.setModal(False)
        self.setObjectName("reviewDialog")
        self.setStyleSheet(parent.styleSheet() + f"""
            QDialog#reviewDialog {{ background: {COLORS.chrome}; }}
            QComboBox {{ color: {COLORS.primary}; background: {COLORS.surface}; padding: 5px; }}
            QComboBox QAbstractItemView {{ color: {COLORS.primary}; background: {COLORS.surface}; }}
            QPushButton#reviewStart {{ background: {COLORS.active}; }}
        """)
        layout = QVBoxLayout(self)
        # The configuration is hidden in the monitor. Fit the visible
        # sections vertically while retaining interactive width resizing.
        layout.setVerticalSizeConstraint(QLayout.SizeConstraint.SetFixedSize)
        self.document = QLabel(self)
        self.document.setTextFormat(Qt.TextFormat.PlainText)
        layout.addWidget(self.document)
        self.state = QLabel(self)
        self.state.setTextFormat(Qt.TextFormat.PlainText)
        self.state.setWordWrap(True)
        layout.addWidget(self.state)

        self.configuration = QWidget(self)
        form = QFormLayout(self.configuration)
        form.setContentsMargins(0, 0, 0, 0)
        self.profile = QComboBox(self.configuration)
        profiles = {DEFAULT_PROMPT_PROFILE: self.tr("Multimodal Review (Schoolbooks)"),
                    TEXTUAL_PROMPT_PROFILE: self.tr("Text Review")}
        for profile_id, profile in PROMPT_PROFILES.items():
            self.profile.addItem(profiles.get(profile_id, profile.name), profile_id)
        self.profile.setCurrentIndex(self.profile.findData(DEFAULT_PROMPT_PROFILE))
        form.addRow(self.tr("Profile"), self.profile)
        language_label = self.tr("Language of explanations")
        language_hint = QLabel(self.tr("The text is reviewed in its original language."), self.configuration)
        language_hint.setWordWrap(True)
        self.explanation_language = QComboBox(self.configuration)
        self.explanation_language.setAccessibleName(language_label)
        self.explanation_language.setAccessibleDescription(language_hint.text())
        self.explanation_language.addItem(self.tr("Same as interface"))
        for code in ("it", "en"):
            self.explanation_language.addItem(LANGUAGES[code].name, code)
        form.addRow(language_label, self.explanation_language)
        form.addRow(language_hint)
        self.model = QComboBox(self.configuration)
        for model_id, label in MODEL_NAMES.items():
            self.model.addItem(label, model_id)
        self.model.setCurrentIndex(self.model.findData(DEFAULT_MODEL))
        form.addRow(self.tr("AI Model"), self.model)
        self.page_mode = QComboBox(self.configuration)
        self.page_mode.addItems([self.tr("Entire Document"), self.tr("Page Range")])
        form.addRow(self.tr("Pages"), self.page_mode)
        self.limits = QWidget(self.configuration)
        self.limits.setToolTip(self.tr("Page 1 is the first page in the PDF, regardless of the printed page number."))
        ranges = QHBoxLayout(self.limits)
        ranges.setContentsMargins(0, 0, 0, 0)
        self.first_page = QSpinBox(self.limits)
        self.last_page = QSpinBox(self.limits)
        self.first_page.setAccessibleName(self.tr("First PDF page"))
        self.last_page.setAccessibleName(self.tr("Last PDF page"))
        first_steps = self._add_page_stepper(ranges, self.first_page, self.tr("Decrease first PDF page"),
                                             self.tr("Increase first PDF page"))
        ranges.addWidget(QLabel("–", self.limits))
        last_steps = self._add_page_stepper(ranges, self.last_page, self.tr("Decrease last PDF page"),
                                            self.tr("Increase last PDF page"))
        ranges.addStretch()
        self._steps = {self.first_page: first_steps, self.last_page: last_steps}
        form.addRow(self.tr("PDF Pages"), self.limits)
        self.context: dict[str, QPlainTextEdit] = {}
        for key, label, height in (("opera", self.tr("Work"), 43), ("destinatari", self.tr("Audience"), 43),
                                   ("indicazioni_aggiuntive", self.tr("Additional Instructions"), 63)):
            field = QPlainTextEdit(self.configuration)
            field.setFixedHeight(height)
            field.setTabChangesFocus(True)
            self.context[key] = field
            form.addRow(label, field)
        self.archive_proposals = QCheckBox(self.tr("Keep proposals in the local archive"), self.configuration)
        self.archive_proposals.setToolTip(self.tr("Save the text of proposals from this review, including rejected proposals."))
        form.addRow(self.archive_proposals)
        layout.addWidget(self.configuration)
        self.notice = QLabel(self)
        self.notice.setTextFormat(Qt.TextFormat.PlainText)
        self.notice.setWordWrap(True)
        layout.addWidget(self.notice)

        self.progress = QLabel(self)
        self.progress.setWordWrap(True)
        layout.addWidget(self.progress)
        self.summary = QLabel(self)
        self.summary.setWordWrap(True)
        layout.addWidget(self.summary)
        self.batches = QListWidget(self)
        self.batches.setAccessibleName(self.tr("Batches without a result"))
        self.batches.setMaximumHeight(125)
        layout.addWidget(self.batches)
        self.retry_hint = QLabel(self.tr("Retrying may incur an additional charge."), self)
        self.retry_hint.setWordWrap(True)
        layout.addWidget(self.retry_hint)

        credential_row = QHBoxLayout()
        self.credentials_button = QPushButton(self.tr("API Key…"), self)
        self.credentials_button.setCheckable(True)
        credential_row.addWidget(self.credentials_button)
        self.credential_status = QLabel(self)
        self.credential_status.setWordWrap(True)
        credential_row.addWidget(self.credential_status, 1)
        layout.addLayout(credential_row)
        self.credential_panel = QWidget(self)
        storage = QHBoxLayout(self.credential_panel)
        storage.setContentsMargins(0, 0, 0, 0)
        self.key = QLineEdit(self.credential_panel)
        self.key.setEchoMode(QLineEdit.EchoMode.Password)
        self.key.setPlaceholderText(self.tr("New OpenAI key"))
        self.key.setAccessibleName(self.tr("New OpenAI key"))
        self.key.setInputMethodHints(Qt.InputMethodHint.ImhHiddenText | Qt.InputMethodHint.ImhSensitiveData
                                     | Qt.InputMethodHint.ImhNoPredictiveText)
        self.store_key = QPushButton(self.tr("Save Key"), self.credential_panel)
        self.delete_key = QPushButton(self.tr("Delete Key"), self.credential_panel)
        storage.addWidget(self.key, 1)
        storage.addWidget(self.store_key)
        storage.addWidget(self.delete_key)
        layout.addWidget(self.credential_panel)
        self.credential_panel.hide()

        actions = QHBoxLayout()
        self.report_button = QPushButton(self.tr("Open Archive"), self)
        self.retry_button = QPushButton(self.tr("Retry Selected"), self)
        self.resume_button = QPushButton(self.tr("Resume Applying"), self)
        self.stop_button = QPushButton(self.tr("Stop"), self)
        self.start_button = QPushButton(self.tr("Start Review"), self)
        self.start_button.setObjectName("reviewStart")
        self.close_button = QPushButton(self.tr("Close"), self)
        actions.addWidget(self.report_button)
        actions.addStretch()
        for button in (self.retry_button, self.resume_button, self.stop_button, self.start_button, self.close_button):
            button.setAutoDefault(False)
            actions.addWidget(button)
        layout.addLayout(actions)
        self.credentials_button.toggled.connect(self._toggle_credentials)
        self.store_key.clicked.connect(self._save_key)
        self.delete_key.clicked.connect(controller.delete_key)
        self.key.textChanged.connect(self._credential_controls)
        self.start_button.clicked.connect(self._start)
        self.stop_button.clicked.connect(lambda: controller.stop(self.document_id))
        self.retry_button.clicked.connect(self._retry)
        self.resume_button.clicked.connect(lambda: controller.resume_application(self.document_id))
        self.report_button.clicked.connect(self._open_archive)
        self.close_button.clicked.connect(self.close)
        self.profile.currentIndexChanged.connect(self.refresh)
        self.page_mode.currentIndexChanged.connect(self.refresh)
        self.first_page.valueChanged.connect(lambda: self._page_changed(self.first_page, self.last_page))
        self.last_page.valueChanged.connect(lambda: self._page_changed(self.last_page, self.first_page))
        self.batches.itemChanged.connect(self._retry_controls)
        controller.changed.connect(self.refresh)
        self.refresh()
        self.resize(500, self.sizeHint().height())

    def _add_page_stepper(self, row: QHBoxLayout, spin: QSpinBox, decrease: str,
                          increase: str) -> tuple[QToolButton, QToolButton]:
        spin.setLocale(presentation_locale())
        spin.setButtonSymbols(QSpinBox.ButtonSymbols.NoButtons)
        spin.setKeyboardTracking(False)
        row.addWidget(spin)
        buttons = []
        for step, direction, label in ((-1, "down", decrease), (1, "up", increase)):
            button = QToolButton(self.limits)
            button.setObjectName("contextStepButton")
            button.setIcon(icon(f"chevron-{direction}"))
            button.setIconSize(QSize(16, 16))
            button.setAccessibleName(label)
            button.setToolTip(label)
            button.setAutoRepeat(True)
            button.clicked.connect(lambda _checked=False, delta=step: spin.stepBy(delta))
            row.addWidget(button)
            buttons.append(button)
        return buttons[0], buttons[1]

    def _sync_page_steps(self) -> None:
        for spin, (down, up) in self._steps.items():
            down.setEnabled(spin.value() > spin.minimum())
            up.setEnabled(spin.value() < spin.maximum())

    def _page_changed(self, edited: QSpinBox, other: QSpinBox) -> None:
        if self.first_page.value() > self.last_page.value():
            other.setValue(edited.value())
        self._sync_page_steps()

    def show_document(self, document_id: str) -> None:
        if self.document_id != document_id:
            self.document_id = document_id
            self._listed_report = None
            self.batches.clear()
            self.page_mode.setCurrentIndex(0)
            self.profile.setCurrentIndex(self.profile.findData(DEFAULT_PROMPT_PROFILE))
            self.explanation_language.setCurrentIndex(0)
            self.archive_proposals.setChecked(False)
            self.model.setCurrentIndex(self.model.findData(DEFAULT_MODEL))
            for field in self.context.values():
                field.clear()
            session = self.controller.manager.sessions.get(document_id)
            count = max(1, session.page_count) if session is not None else 1
            with QSignalBlocker(self.first_page), QSignalBlocker(self.last_page):
                for spin in (self.first_page, self.last_page):
                    spin.setRange(1, count)
                self.first_page.setValue(1)
                self.last_page.setValue(count)
            self._sync_page_steps()
        self.controller.refresh_credentials()
        self.refresh()
        if self.isMinimized():
            self.showNormal()
        else:
            self.show()
        self.raise_()
        self.activateWindow()

    def hideEvent(self, event) -> None:
        self.key.clear()
        self.credentials_button.setChecked(False)
        super().hideEvent(event)

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._fit_notice()

    def _fit_notice(self) -> None:
        # The fixed-height dialog uses size hints, which can wrap a QLabel
        # at a different width from the one it will actually receive.
        margins = self.layout().contentsMargins()
        width = self.contentsRect().width() - margins.left() - margins.right()
        height = self.notice.heightForWidth(width)
        if height >= 0 and self.notice.minimumHeight() != height:
            self.notice.setFixedHeight(height)

    def _toggle_credentials(self, visible: bool) -> None:
        self.credential_panel.setVisible(visible)
        if visible:
            self.key.setFocus()
        else:
            self.key.clear()

    def _save_key(self) -> None:
        value = self.key.text()
        self.key.clear()
        self.controller.save_key(value)

    def _credential_controls(self) -> None:
        enabled = not self.controller.closing and not self.controller.credential_busy
        self.key.setEnabled(enabled)
        self.store_key.setEnabled(enabled and bool(self.key.text()))
        self.delete_key.setEnabled(enabled and self.controller.credential_state == "vault")

    def _start(self) -> None:
        if not self.start_button.isEnabled():
            return
        self.first_page.interpretText()
        self.last_page.interpretText()
        whole = self.page_mode.currentIndex() == 0
        first = 0 if whole else self.first_page.value() - 1
        last = self.last_page.maximum() - 1 if whole else self.last_page.value() - 1
        editorial = {name: field.toPlainText() for name, field in self.context.items() if field.toPlainText().strip()}
        profile = self.profile.currentData()
        if self.controller.start(self.document_id, profile=profile, first=first, last=last,
                                 context=editorial, model=self.model.currentData(),
                                 explanation_language=self.explanation_language.currentData() or self._interface_language,
                                 archive_textual_proposals=(profile == TEXTUAL_PROMPT_PROFILE
                                                            and self.archive_proposals.isChecked())):
            self.archive_proposals.setChecked(False)

    def _selected_batches(self) -> tuple[str, ...]:
        return tuple(self.batches.item(index).data(Qt.ItemDataRole.UserRole)
                     for index in range(self.batches.count())
                     if self.batches.item(index).checkState() == Qt.CheckState.Checked)

    def _retry(self) -> None:
        if self.retry_button.isEnabled():
            self.controller.retry(self.document_id, self._selected_batches())

    def _open_archive(self) -> None:
        entry = self.controller.entries.get(self.document_id)
        if entry is not None and entry.report is not None:
            if not QDesktopServices.openUrl(QUrl.fromLocalFile(str(entry.job.store.directory))):
                self.state.setText(self.tr("Could not open the local archive."))

    def _retry_controls(self) -> None:
        can_retry = self.controller.can_retry(self.document_id) and not self.controller.closing
        has_choices = any(self.batches.item(index).data(Qt.ItemDataRole.UserRole)
                          for index in range(self.batches.count()))
        self.retry_button.setVisible(can_retry and has_choices)
        self.retry_hint.setVisible(can_retry and has_choices)
        self.retry_button.setEnabled(can_retry and bool(self._selected_batches())
                                     and not self.controller.credential_busy
                                     and self.controller.credential_state in ("vault", "environment"))

    def _update_batches(self, report: dict | None) -> None:
        if report is self._listed_report:
            return
        self._listed_report = report
        self.batches.clear()
        for batch in (report or {}).get("batches", ()):
            status = batch["status"]
            if status == "completed":
                continue
            label = self.tr(BATCH_STATES[status]) if status in BATCH_STATES else self.tr("No result")
            if report.get("profile") == TEXTUAL_PROMPT_PROFILE:
                detail = DIAGNOSTICS.get(batch.get("error"))
                text = self.tr("Batch {batch} · {status}").format(batch=number(batch["batch"]), status=label)
                if detail is not None:
                    text = self.tr("{state} · {detail}").format(state=text, detail=self.tr(detail))
                QListWidgetItem(text, self.batches)
                continue
            first, last = batch["target_pages"][0] + 1, batch["target_pages"][-1] + 1
            text = (self.tr("Page {page} · {status}").format(page=number(first), status=label) if first == last else
                    self.tr("Pages {first}–{last} · {status}").format(first=number(first), last=number(last), status=label))
            row = QListWidgetItem(text, self.batches)
            if status != "too_large":
                row.setData(Qt.ItemDataRole.UserRole, batch["batch_id"])
                row.setFlags(row.flags() | Qt.ItemFlag.ItemIsUserCheckable)
                row.setCheckState(Qt.CheckState.Unchecked)

    def refresh(self) -> None:
        controller = self.controller
        session = controller.manager.sessions.get(self.document_id)
        entry = controller.entries.get(self.document_id)
        preparing = controller.preparing(self.document_id)
        report = entry.report if entry is not None and not preparing else None
        ready = session is not None and session.lifecycle == Lifecycle.READY
        running = controller.busy(self.document_id)
        textual = entry is not None and entry.job.settings.profile == TEXTUAL_PROMPT_PROFILE
        limits = self.page_mode.currentIndex() == 1
        self.document.setText(Path(session.canonical_path).name if session is not None else
                              entry.title if entry is not None else self.tr("Document closed"))
        self.configuration.setVisible(ready and not running)
        self.notice.setVisible(ready and not running)
        textual_setup = self.profile.currentData() == TEXTUAL_PROMPT_PROFILE
        self.notice.setText(self._notice_text(textual_setup))
        form = self.configuration.layout()
        form.setRowVisible(self.archive_proposals, textual_setup)
        form.setRowVisible(self.limits, limits)
        self._fit_notice()
        self.start_button.setVisible(ready and not running)
        self.start_button.setEnabled(ready and not session.saving and not controller.closing
                                     and not controller.credential_busy
                                     and controller.credential_state in ("vault", "environment"))
        self.stop_button.setVisible(running)
        self.stop_button.setEnabled(not (entry and entry.stopping) and not controller.closing)
        self.resume_button.setVisible(controller.can_resume_application(self.document_id))
        self.report_button.setVisible(report is not None and not report.get("archive_error")
                                      and ("cycle" in report or "binding" in report))
        issue = controller.errors.get(self.document_id)
        state = self.tr(DIAGNOSTICS[issue]) if issue in DIAGNOSTICS else ""
        if not state:
            if running:
                state = (self.tr("Stopping…") if entry and entry.stopping else
                         self.tr("Preparing…") if preparing else
                         self.tr("Applying annotations…") if entry and entry.phase == "application" else
                         self.tr(TEXTUAL_PHASES[entry.phase]) if entry and entry.phase in TEXTUAL_PHASES else
                         self.tr("Analyzing…") if entry and entry.progress is not None else self.tr("Preparing…"))
            elif report is not None:
                state = self._report_state(report)
            elif not ready:
                state = self.tr("The document tab is unavailable.")
        self.state.setText(state)
        self.state.setVisible(bool(state))
        progress = entry.progress if entry is not None and not preparing else None
        self.progress.setVisible(progress is not None or running)
        if progress is not None:
            details = [self._progress_text(entry.job.settings.model, progress, textual)]
            if running and progress.rate_waiting_batches and not entry.stopping:
                count = progress.rate_waiting_batches
                details.append(self.tr("Batches waiting due to API limits: {count}", None, count).format(count=number(count)))
            self.progress.setText("\n".join(details))
        elif running:
            pages = controller.requested_pages(self.document_id)
            range_count = number(pages) if pages is not None else self.tr("Unavailable")
            self.progress.setText(self.tr("Pages requested: {pages}\nProgress and estimated cost are unavailable.")
                                  .format(pages=range_count))
        app = (report or {}).get("application")
        self.summary.setVisible(app is not None)
        if app is not None:
            self.summary.setText(self._application_summary(app, textual))
        self._update_batches(report)
        self.batches.setVisible(self.batches.count() > 0)
        self._retry_controls()
        credentials = self.tr(CREDENTIAL_STATES[controller.credential_state])
        if controller.credential_busy:
            credentials = self.tr("Updating API key…")
        elif controller.credential_error:
            source = CREDENTIAL_ERRORS.get(controller.credential_error)
            credentials = self.tr(source) if source is not None else self.tr("Could not access Windows credentials.")
        self.credential_status.setText(credentials)
        self._credential_controls()

    def _notice_text(self, textual: bool) -> str:
        if textual:
            return self.tr("The extracted text, page references and any relevant notes are sent to OpenAI. "
                           "The PDF and its images stay on your computer.\n\n"
                           "Any editorial information you enter is sent to the AI service. Corrections are added to the PDF as annotations. "
                           "Using AI incurs a cost. Annotations are applied only to the selected pages.")
        return self.tr("The selected pages, any adjacent pages used for context, and existing annotations are sent to OpenAI. "
                       "Supplementary metadata and attachments are removed from the extract.\n\n"
                       "Any editorial information you enter is sent to the AI service. Corrections are added to the PDF as annotations. "
                       "Using AI incurs a cost.")

    def _report_state(self, report: dict) -> str:
        state = [self.tr(JOB_STATES[report["status"]]) if report["status"] in JOB_STATES else self.tr("Error")]
        error = report.get("error")
        if error:
            state.append(self.tr(DIAGNOSTICS[error]) if error in DIAGNOSTICS else self.tr("The review requires attention."))
        if (report.get("archive_error") or report.get("proposal_archive_error")) and error != "persistence_failed":
            state.append(self.tr(DIAGNOSTICS["persistence_failed"]))
        application = report.get("application", {})
        if application.get("status") in ("interrupted", "failed"):
            state.append(self.tr("Applying annotations was interrupted") if application["status"] == "interrupted"
                         else self.tr("Applying annotations is incomplete"))
            if application.get("error") in ("REVIEW_SOURCE_CHANGED", "REVIEW_SNAPSHOT_CHANGED",
                                             "REVIEW_SNAPSHOT_UNKNOWN", "session_invalid"):
                state.append(self.tr("The document or snapshot is no longer valid for this review."))
        elif application.get("status") == "deferred" and error in ("persistence_failed", "review_recovery_unavailable"):
            state.append(self.tr("Applying annotations has not started"))
        return " · ".join(state)

    def _cost(self, value: Decimal | str | None, unknown: int) -> str:
        if value is None:
            return self.tr("Unavailable")
        amount = number(Decimal(value))
        if unknown:
            return self.tr("{amount} USD (partial, {count} with unknown cost)", None, unknown).format(
                amount=amount, count=number(unknown))
        return self.tr("{amount} USD").format(amount=amount)

    def _progress_text(self, model: str, progress, textual: bool) -> str:
        counts = {name: number(getattr(progress, name)) for name in (
            "pages_total", "pages_analyzed", "batches_completed", "batches_total", "batches_failed", "corrections")}
        usage = self._cost(progress.cost_usd, progress.unknown_cost_attempts)
        if textual:
            return self.tr("Job model: {model} · Pages requested: {pages_total}\n"
                           "Successful batches: {batches_completed}/{batches_total} · Batches without a result: {batches_failed}\n"
                           "Proposals received: {corrections}\nConservative estimate: {planned} · API usage cost: {usage}").format(
                               model=MODEL_NAMES[model], planned=self._cost(progress.planned_cost_usd, 0), usage=usage, **counts)
        return self.tr("Job model: {model}\nPages analyzed: {pages_analyzed}/{pages_total} · "
                       "Successful batches: {batches_completed}/{batches_total}\n"
                       "Batches without a result: {batches_failed} · Corrections: {corrections}\nEstimated cost: {usage}").format(
                           model=MODEL_NAMES[model], usage=usage, **counts)

    def _application_summary(self, result: dict, textual: bool) -> str:
        if textual:
            counts = {key: number(result["counts"].get(key, 0))
                      for key in ("unsupported", "duplicate", "conflict", "not_attempted", "uncertain")}
            return self.tr("Applied: {applied} · Rejected: {rejected} · Unsupported: {unsupported}\n"
                           "Duplicates: {duplicate} · Conflicts: {conflict} · Not attempted: {not_attempted} · Uncertain: {uncertain}").format(
                               applied=number(result["applied"]), rejected=number(result["rejected"]), **counts)
        counts = {key: number(result[key]) if key in result else "—" for key in (
            "pages_not_analyzed", "applied", "already_applied", "discarded", "errors", "uncertain")}
        return self.tr("Pages not analyzed: {pages_not_analyzed} · Applied: {applied} · Already applied: {already_applied}\n"
                       "Discarded: {discarded} · Errors: {errors} · Uncertain: {uncertain}").format(**counts)
