"""The empty document surface, hosted below the existing tab chrome."""

from PySide6.QtCore import QEvent, QObject, QSize, Qt
from PySide6.QtGui import QAction, QIcon
from PySide6.QtWidgets import (QLabel, QPushButton, QScrollArea, QSizePolicy, QSpacerItem,
                               QVBoxLayout, QWidget)

from .branding import APPLICATION_NAME, LOGO_DARK_PATH, application_version
from .theme import GAP, SHADOW_OFFSET, SurfaceShadow
from .typography import WELCOME_TITLE_SIZE, display_font, status_font
from .ui_chrome import icon


class WelcomePanel(QScrollArea):
    def __init__(self, parent: QWidget, chrome_height: int, open_action: QAction) -> None:
        super().__init__(parent)
        self._chrome_height = chrome_height
        self.setObjectName("welcomePanel")
        self.setFrameShape(QScrollArea.Shape.NoFrame)
        self.setWidgetResizable(True)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        surface = QWidget()
        surface.setObjectName("welcomeSurface")
        self.setWidget(surface)
        layout = QVBoxLayout(surface)
        layout.setContentsMargins(16, 10, 16, 10)
        layout.setSpacing(0)
        center = Qt.AlignmentFlag.AlignHCenter

        group = QVBoxLayout()
        group.setSpacing(0)
        logo = QLabel()
        logo.setObjectName("welcomeLogo")
        logo.setPixmap(QIcon(str(LOGO_DARK_PATH)).pixmap(QSize(200, 89), 3.0))
        logo.setFixedSize(200, 89)
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        group.addWidget(logo, alignment=center)
        group.addSpacing(10)
        title = QLabel(self.tr("Open a PDF"))
        title.setObjectName("welcomeTitle")
        title.setFont(display_font(WELCOME_TITLE_SIZE))
        group.addWidget(title, alignment=center)
        group.addSpacing(GAP)
        hint = QLabel(self.tr("Drag a document into this window"))
        hint.setObjectName("welcomeHint")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        group.addWidget(hint)
        group.addSpacing(12)
        self.open_button = QPushButton(self.tr("Open PDF…"))
        self.open_button.setObjectName("welcomeOpen")
        self.open_button.setIcon(icon("open-folder", size=18))
        self.open_button.setIconSize(QSize(18, 18))
        self.open_button.setFont(display_font())
        self.open_button.setGraphicsEffect(SurfaceShadow(self.open_button))
        self.open_button.clicked.connect(open_action.trigger)
        group.addWidget(self.open_button, alignment=center)
        group.addSpacing(GAP + SHADOW_OFFSET)
        shortcut = QLabel(open_action.shortcut().toString())
        shortcut.setObjectName("welcomeHint")
        shortcut.setFont(status_font(self.font()))
        group.addWidget(shortcut, alignment=center)

        footer = QLabel(self.tr("{app_name} · v{version}").format(
            app_name=APPLICATION_NAME, version=application_version()))
        footer.setObjectName("welcomeHint")
        footer.setFont(status_font(self.font()))
        # Balance the footer vertically, giving back its mirror space in short windows.
        layout.addSpacerItem(QSpacerItem(0, footer.sizeHint().height() + 4,
                                         QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Preferred))
        layout.addStretch()
        layout.addLayout(group)
        layout.addStretch()
        layout.addSpacing(4)
        layout.addWidget(footer, alignment=center)
        parent.installEventFilter(self)
        self._fit_parent()

    def _fit_parent(self) -> None:
        parent = self.parentWidget()
        self.setGeometry(0, self._chrome_height, parent.width(),
                         max(0, parent.height() - self._chrome_height))

    def eventFilter(self, watched: QObject, event: QEvent) -> bool:
        if watched is self.parentWidget() and event.type() == QEvent.Type.Resize:
            self._fit_parent()
        return super().eventFilter(watched, event)
