"""Configure, confirm and monitor the two PDF derivation modes."""

from pathlib import Path

from PySide6.QtCore import QItemSelection, QItemSelectionModel, QSignalBlocker, Qt, QTimer, QUrl
from PySide6.QtGui import QDesktopServices, QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QAbstractItemView, QDialog, QDialogButtonBox, QFileDialog, QFrame, QHBoxLayout,
    QLabel, QLineEdit, QListWidget, QListWidgetItem, QPlainTextEdit, QProgressBar, QPushButton,
    QRadioButton, QStackedWidget, QVBoxLayout, QWidget,
)

from ..util.paths import SaveTarget
from ..worker.protocol import ErrorInfo
from .derivation_coordinator import DerivationResult, DerivationSource
from .derivation_selection import PageSelection, PageSelectionError
from .document_manager import DocumentManager
from .document_session import Lifecycle
from .error_presentation import error_text
from .localization import number
from .page_thumbnails import PageGrid
from .ui_chrome import COLORS


class DerivationDialog(QDialog):
    def __init__(self, manager: DocumentManager, document_id: str, parent=None) -> None:
        super().__init__(parent)
        self.manager, self.document_id = manager, document_id
        self.session = manager.sessions[document_id]
        self.choice: QFileDialog | None = None
        self.phase = "configure"
        self.result_folder: Path | None = None
        self.fields = {"split": "", "extract": ""}
        self.destinations: dict[str, Path] = {}
        self.selection = PageSelection("split", self.session.page_count)
        self.selection_error = ""
        self.setWindowTitle(self.tr("Split and Extract Pages"))
        self.setWindowModality(Qt.WindowModality.WindowModal)
        self.setObjectName("derivationDialog")
        if parent is not None:
            self.setFont(parent.font())
        self.setStyleSheet(f"""
            QDialog#derivationDialog {{ background: {COLORS.chrome}; }}
            QListView#derivationPages {{ background: {COLORS.app}; border: 1px solid {COLORS.border};
                                        border-radius: 6px; }}
            QListView#derivationPages QScrollBar:vertical {{ background: {COLORS.chrome}; width: 10px; }}
            QListView#derivationPages QScrollBar::handle:vertical {{
                background: {COLORS.disabled}; border-radius: 4px; min-height: 26px;
            }}
            QListView#derivationPages QScrollBar::add-line:vertical,
            QListView#derivationPages QScrollBar::sub-line:vertical {{ height: 0px; }}
            QDialog#derivationDialog QRadioButton::indicator {{
                width: 12px; height: 12px; border: 1px solid {COLORS.secondary}; border-radius: 7px;
            }}
            QDialog#derivationDialog QRadioButton::indicator:checked {{
                border-color: {COLORS.accent};
                background: qradialgradient(cx:0.5, cy:0.5, radius:0.5, fx:0.5, fy:0.5,
                    stop:0.55 {COLORS.accent}, stop:0.62 {COLORS.chrome});
            }}
            QPushButton#derivationContinue:enabled {{ background: {COLORS.active}; }}
            QPushButton#derivationContinue:hover:enabled {{ background: {COLORS.pressed}; }}
            QFrame#derivationNotice {{
                background: {COLORS.surface}; border: 1px solid {COLORS.border}; border-radius: 6px;
            }}
            QLabel#derivationErrorHeading {{ color: #FFC9BD; font-weight: bold; }}
        """)
        self.resize(860, 690)
        self.setMinimumSize(510, 505)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(8)
        self.document = QLabel(textFormat=Qt.TextFormat.PlainText)
        layout.addWidget(self.document)
        self.notice = QFrame()
        self.notice.setObjectName("derivationNotice")
        notice_layout = QVBoxLayout(self.notice)
        notice_layout.setContentsMargins(10, 7, 10, 7)
        notice_layout.setSpacing(3)
        self.notice_heading = QLabel(self.tr("Operation Failed"))
        self.notice_heading.setObjectName("derivationErrorHeading")
        notice_layout.addWidget(self.notice_heading)
        self.message = QLabel(wordWrap=True, textFormat=Qt.TextFormat.PlainText)
        self.message.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        notice_layout.addWidget(self.message)
        self.details = QPlainTextEdit(readOnly=True)
        self.details.setAccessibleName(self.tr("Recovery paths"))
        self.details.setMaximumHeight(78)
        self.details.hide()
        notice_layout.addWidget(self.details)
        self.notice.hide()
        layout.addWidget(self.notice)
        self.stack = QStackedWidget()
        layout.addWidget(self.stack, 1)
        self._build_configuration()
        self._build_destinations()
        self.progress = QProgressBar(textVisible=False)
        self.progress.setAccessibleName(self.tr("PDF operation progress"))
        self.progress.setRange(0, 0)
        self.progress.hide()
        layout.addWidget(self.progress)
        self.buttons = QDialogButtonBox()
        self.primary = self.buttons.addButton(self.tr("Continue…"), QDialogButtonBox.ButtonRole.AcceptRole)
        self.secondary = self.buttons.addButton(QDialogButtonBox.StandardButton.Cancel)
        self.secondary.setText(self.tr("Close"))
        self.primary.setObjectName("derivationContinue")
        self.primary.clicked.connect(self._next)
        self.buttons.rejected.connect(self.reject)
        layout.addWidget(self.buttons)

        manager.derivations.confirmation_needed.connect(self._confirm_paths)
        manager.derivations.finished.connect(self._operation_finished)
        manager.session_changed.connect(self._session_changed)
        self.finished.connect(self._clear)
        self.preview_timer = QTimer(self, interval=25)
        self.preview_timer.timeout.connect(self._poll)
        self.preview_timer.start()
        if self.session.page_count == 1:
            self.extract.setChecked(True)
        self._switch_mode()
        self._session_changed(document_id)

    def _build_configuration(self) -> None:
        self.config = QWidget()
        layout = QVBoxLayout(self.config)
        layout.setContentsMargins(0, 0, 0, 0)
        modes = QHBoxLayout()
        self.split = QRadioButton(self.tr("Split PDF"))
        self.extract = QRadioButton(self.tr("Extract Pages"))
        self.split.setChecked(True)
        modes.addWidget(self.split)
        modes.addWidget(self.extract)
        modes.addStretch(1)
        layout.addLayout(modes)
        self.instruction = QLabel()
        layout.addWidget(self.instruction)
        self.grid = PageGrid(self.session, self.manager.resident_budget)
        self.grid.setMinimumHeight(180)
        layout.addWidget(self.grid, 1)
        self.grid.clicked.connect(self._page_clicked)
        self.grid.selectionModel().selectionChanged.connect(self._grid_selected)
        split_shortcut = QShortcut(QKeySequence(Qt.Key.Key_Space), self.grid)
        split_shortcut.setContext(Qt.ShortcutContext.WidgetShortcut)
        split_shortcut.activated.connect(self._toggle_current_break)
        controls = QHBoxLayout()
        self.field_label = QLabel()
        self.field = QLineEdit()
        self.field.setObjectName("derivationPageInput")
        self.field_label.setBuddy(self.field)
        self.field.textChanged.connect(self._parse_field)
        self.all_pages = QPushButton(self.tr("Select All"))
        self.no_pages = QPushButton(self.tr("Clear Selection"))
        self.all_pages.clicked.connect(lambda: self._set_extraction(tuple(range(self.session.page_count))))
        self.no_pages.clicked.connect(lambda: self._set_extraction(()))
        for widget in (self.field_label, self.field, self.all_pages, self.no_pages):
            controls.addWidget(widget)
        layout.addLayout(controls)
        self.summary = QLabel()
        layout.addWidget(self.summary)
        self.intervals = QListWidget()
        self.intervals.setObjectName("derivationIntervals")
        self.intervals.setAccessibleName(self.tr("Page ranges for the resulting PDFs"))
        self.intervals.setMaximumHeight(82)
        self.intervals.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        layout.addWidget(self.intervals)
        policy_notice = QLabel(
            self.tr("Pages and annotations are preserved. Other document information, such as metadata, bookmarks and digital signatures, may be omitted."),
            wordWrap=True,
        )
        policy_notice.setObjectName("derivationPolicyNotice")
        layout.addWidget(policy_notice)
        self.extract.toggled.connect(self._switch_mode)
        self.stack.addWidget(self.config)

    def _build_destinations(self) -> None:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        self.dest_status = QLabel(wordWrap=True, textFormat=Qt.TextFormat.PlainText)
        layout.addWidget(self.dest_status)
        self.targets = QListWidget()
        self.targets.setObjectName("derivationTargets")
        self.targets.setAccessibleName(self.tr("Destination file names"))
        self.targets.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        layout.addWidget(self.targets, 1)
        self.stack.addWidget(page)

    @property
    def mode(self) -> str:
        return "split" if self.split.isChecked() else "extract"

    def _switch_mode(self) -> None:
        split = self.mode == "split"
        self.instruction.setText(self.tr("Specify the pages after which to split the document.") if split else
                                 self.tr("Select the pages to include in the new PDF."))
        self.field_label.setText(self.tr("Split After") if split else self.tr("Pages"))
        self.field.setPlaceholderText("15, 30" if split else "1–5, 8, 12–16")
        self.all_pages.setVisible(not split)
        self.no_pages.setVisible(not split)
        self.intervals.setVisible(split)
        self.grid.pages.split = split
        self.grid.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection if split else
                                   QAbstractItemView.SelectionMode.ExtendedSelection)
        with QSignalBlocker(self.field):
            self.field.setText(self.fields[self.mode])
        self._parse_field(self.field.text())

    def _parse_field(self, text: str) -> None:
        self.fields[self.mode] = text
        try:
            selection = PageSelection.parse(self.mode, self.session.page_count, text)
        except PageSelectionError as exc:
            if self.selection.mode != self.mode:
                self.selection = PageSelection(self.mode, self.session.page_count)
                self._apply_selection()
            self.selection_error = self._selection_message(exc)
        else:
            self.selection = selection
            self.selection_error = ""
            self._apply_selection()
        self._update_selection()

    def _selection_message(self, issue: PageSelectionError) -> str:
        match issue.reason:
            case "split_syntax":
                return self.tr("Enter page numbers separated by commas.")
            case "extract_syntax":
                return self.tr("Enter page numbers or ranges separated by commas.")
            case "page_range":
                return self.tr("Use page numbers from 1 to {limit}.").format(limit=number(issue.limit))
            case "single_page":
                return self.tr("This PDF has only one page.")
            case "duplicate_split":
                return self.tr("List each split point only once.")
        return self.tr("Invalid page number.")

    def _apply_selection(self) -> None:
        if self.mode == "split":
            self.grid.pages.breaks = self.selection.indices
        else:
            self.grid.range_anchor = None
            selected = QItemSelection()
            for first, last in self.selection.ranges:
                selected.select(self.grid.pages.index(first), self.grid.pages.index(last))
            model = self.grid.selectionModel()
            with QSignalBlocker(model):
                model.select(selected, QItemSelectionModel.SelectionFlag.ClearAndSelect)
        self.grid.viewport().update()

    def _page_clicked(self, index) -> None:
        if self.mode != "split" or index.row() >= self.session.page_count - 1:
            return
        points = set(self.selection.indices)
        points.symmetric_difference_update((index.row(),))
        self._from_grid(tuple(sorted(points)))

    def _grid_selected(self) -> None:
        if self.mode == "extract":
            self._from_grid(tuple(sorted(index.row() for index in self.grid.selectedIndexes())))

    def _set_extraction(self, indices: tuple[int, ...]) -> None:
        self._from_grid(indices)
        self._apply_selection()

    def _toggle_current_break(self) -> None:
        index = self.grid.currentIndex()
        if self.phase == "configure" and self.mode == "split" and index.isValid():
            self._page_clicked(index)

    def _from_grid(self, indices: tuple[int, ...]) -> None:
        selection = PageSelection(self.mode, self.session.page_count, indices)
        with QSignalBlocker(self.field):
            self.field.setText(selection.text)
        self.fields[self.mode] = self.field.text()
        self.selection, self.selection_error = selection, ""
        if self.mode == "split":
            self.grid.pages.breaks = indices
            self.grid.viewport().update()
        self._update_selection()

    def _update_selection(self) -> None:
        self.intervals.clear()
        if self.selection_error:
            self.summary.setText(self.selection_error)
        elif self.mode == "split":
            count = len(self.selection.indices) + 1
            self.summary.setText(self.tr("Resulting PDFs: {count}", None, count).format(count=number(count)) if count > 1 else
                                 (self.tr("Splitting requires at least two pages.") if self.session.page_count == 1 else
                                  self.tr("Select at least one split point.")))
            if count > 1:
                self.intervals.addItems([self._range_label(i, first + 1, last + 1)
                                         for i, (first, last) in enumerate(self.selection.ranges, 1)])
        else:
            count = len(self.selection.indices)
            self.summary.setText(self.tr("Selected pages: {count}", None, count).format(count=number(count)))
        self._update_buttons()

    def _range_label(self, index: int, first: int, last: int) -> str:
        if first == last:
            return self.tr("PDF {index}: page {page}").format(index=number(index), page=number(first))
        return self.tr("PDF {index}: pages {first}–{last}").format(
            index=number(index), first=number(first), last=number(last))

    def _update_buttons(self) -> None:
        ready = (self.phase == "configure" and self.choice is None and not self.selection_error
                 and bool(self.selection.indices) and self.manager.derivations.available(self.document_id))
        self.primary.setEnabled(ready or self.phase in ("review", "done"))

    def _poll(self) -> None:
        if self.phase == "configure":
            self.grid.preview.poll()
            self._update_buttons()

    def _session_changed(self, document_id: str) -> None:
        if document_id != self.document_id:
            return
        if self.session.lifecycle in (Lifecycle.CLOSING, Lifecycle.CLOSED):
            self.reject()
            return
        name = Path(self.session.canonical_path).name
        count = self.session.page_count
        self.document.setText(self.tr("{name} · Pages: {count}", None, count).format(name=name, count=number(count)))
        if self.phase == "configure" and self.session.lifecycle == Lifecycle.FAILED and self.session.error:
            self._message(error_text(self.session.error), failed=True)
        self._update_buttons()

    def _choose_destination(self) -> None:
        source = DerivationSource.current(self.session)
        selection = self.selection
        original = Path(source.identity.canonical_path)
        previous = self.destinations.get(selection.mode)
        if selection.mode == "split":
            dialog = QFileDialog(self, self.tr("Choose a Folder for the PDFs"), str(previous or original.parent))
            dialog.setFileMode(QFileDialog.FileMode.Directory)
            dialog.setOption(QFileDialog.Option.ShowDirsOnly)
        else:
            suggested_name = self.tr("{stem}_extracted.pdf").format(stem=original.stem)
            path = previous or original.with_name(suggested_name)
            dialog = QFileDialog(self, self.tr("Save Extracted PDF"), str(path.parent), self.tr("PDF (*.pdf)"))
            dialog.setAcceptMode(QFileDialog.AcceptMode.AcceptSave)
            dialog.setFileMode(QFileDialog.FileMode.AnyFile)
            dialog.setDefaultSuffix("pdf")
            dialog.selectFile(path.name)
            # Identity-bound overwrite confirmation occurs on the next screen.
            dialog.setOption(QFileDialog.Option.DontConfirmOverwrite)
        self.choice = dialog
        self._update_buttons()
        dialog.fileSelected.connect(lambda path: self._destination_selected(source, selection, path))
        dialog.finished.connect(self._picker_closed)
        dialog.finished.connect(dialog.deleteLater)
        dialog.open()

    def _picker_closed(self) -> None:
        self.choice = None
        self._update_buttons()

    def _destination_selected(self, source: DerivationSource, selection: PageSelection, path: str) -> None:
        self.destinations[selection.mode] = Path(path)
        self._busy("resolving", self.tr("Checking destinations…"))
        error = self.manager.derivations.start(
            self.document_id, source, selection, selection.paths(Path(source.identity.canonical_path), Path(path)))
        if error is not None:
            self._operation_finished(self.document_id, DerivationResult(error=error))

    def _confirm_paths(self, key: str, targets: tuple[SaveTarget, ...]) -> None:
        if key != self.document_id:
            return
        self.phase = "review"
        self.stack.setCurrentIndex(1)
        self.targets.clear()
        replace = False
        for target in targets:
            item = QListWidgetItem(target.canonical_path)
            item.setToolTip(target.canonical_path)
            if target.existing is not None:
                item.setText(self.tr("{path}  (already exists)").format(path=target.canonical_path))
                replace = True
            self.targets.addItem(item)
        self.dest_status.setText(self.tr("Files marked as already existing will be replaced.") if replace else
                                 self.tr("Check the PDF file names before creating them."))
        self.primary.setText(self.tr("Replace and Create PDFs") if replace else self.tr("Create PDFs"))
        self.secondary.setText(self.tr("Back"))
        self.secondary.setDefault(replace)
        self.primary.setDefault(not replace)
        self.progress.hide()
        self._message("")
        self._update_buttons()

    def _busy(self, phase: str, message: str) -> None:
        self.grid.preview.cancel()
        self.phase = phase
        self.config.setEnabled(False)
        self.secondary.setText(self.tr("Cancel"))
        self.secondary.setEnabled(True)
        self.progress.show()
        self.details.hide()
        self._message(message)
        self._update_buttons()

    def _operation_finished(self, key: str, result: DerivationResult) -> None:
        if key != self.document_id:
            return
        self.progress.hide()
        self.secondary.setEnabled(True)
        details = "\n".join(result.recovery_paths)
        self.details.setPlainText(details)
        self.details.setVisible(bool(details))
        if result.error is not None or not result.paths:
            self.phase = "configure"
            self.stack.setCurrentIndex(0)
            self.config.setEnabled(True)
            self.primary.setText(self.tr("Continue…"))
            self.primary.setDefault(True)
            self.secondary.setText(self.tr("Close"))
            message = error_text(result.error) if result.error else self.tr("No PDF was created.")
            cancelled = result.error is not None and result.error.code == "DERIVE_CANCELLED"
            if details:
                message = self.tr("{message}\nRecovery paths").format(message=message)
            self._message(message, failed=not cancelled)
        else:
            self.phase = "done"
            self.grid.preview.clear()
            self.stack.setCurrentIndex(1)
            self.targets.clear()
            self.targets.addItems(result.paths)
            folders = {Path(path).parent for path in result.paths}
            self.result_folder = next(iter(folders)) if len(folders) == 1 else None
            count = len(result.paths)
            self.dest_status.setText(self.tr("PDFs created: {count}.", None, count).format(count=number(count)))
            self.primary.setText(self.tr("Open Folder"))
            self.primary.setVisible(self.result_folder is not None)
            self.secondary.setText(self.tr("Close"))
            self.secondary.setDefault(True)
            self._message(self.tr("Temporary files to remove") if details else "")
        self._update_buttons()

    def _message(self, text: str, *, failed: bool = False) -> None:
        self.message.setText(text)
        self.notice_heading.setVisible(failed)
        self.notice.setVisible(bool(text))

    def _next(self) -> None:
        if self.phase == "configure" and self.primary.isEnabled():
            self._choose_destination()
        elif self.phase == "review":
            self._busy("creating", self.tr("Creating and validating PDFs…"))
            self.manager.derivations.confirm(self.document_id)
        elif self.phase == "done" and self.result_folder is not None:
            if not QDesktopServices.openUrl(QUrl.fromLocalFile(str(self.result_folder))):
                self._message(self.tr("Could not open the folder."))

    def reject(self) -> None:
        if self.phase == "creating":
            self._message(self.tr("Requesting cancellation…"))
            self.secondary.setEnabled(False)
            self.manager.derivations.cancel(self.document_id)
        elif self.phase in ("resolving", "review"):
            self.manager.derivations.cancel(self.document_id)
        else:
            super().reject()

    def _clear(self) -> None:
        self.preview_timer.stop()
        self.grid.preview.clear()
        if self.choice is not None:
            self.choice.reject()
