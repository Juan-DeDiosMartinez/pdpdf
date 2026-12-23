"""Application confirmations with standard Qt button roles."""

from PySide6.QtCore import QCoreApplication, QT_TRANSLATE_NOOP, Qt
from PySide6.QtWidgets import QMessageBox, QWidget

from .theme import apply_palette


_LABELS = {
    QMessageBox.StandardButton.Save: QT_TRANSLATE_NOOP("Confirmation", "Save"),
    QMessageBox.StandardButton.Discard: QT_TRANSLATE_NOOP("Confirmation", "Don't Save"),
    QMessageBox.StandardButton.Cancel: QT_TRANSLATE_NOOP("Confirmation", "Cancel"),
    QMessageBox.StandardButton.Yes: QT_TRANSLATE_NOOP("Confirmation", "Yes"),
    QMessageBox.StandardButton.Close: QT_TRANSLATE_NOOP("Confirmation", "Close"),
}


def warning_dialog(title: str, text: str, buttons: QMessageBox.StandardButton,
                   parent: QWidget) -> QMessageBox:
    dialog = QMessageBox(QMessageBox.Icon.Warning, title, text, buttons, parent)
    apply_palette(dialog)
    dialog.setTextFormat(Qt.TextFormat.PlainText)
    for standard, label in _LABELS.items():
        button = dialog.button(standard)
        if button is not None:
            button.setText(QCoreApplication.translate("Confirmation", label))
    return dialog
