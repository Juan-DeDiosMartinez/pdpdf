"""Shared Qt controls, action glyphs and annotation swatches."""

from __future__ import annotations

from PySide6.QtCore import QCoreApplication, QEvent, QPointF, QRect, QRectF, QSize, QT_TRANSLATE_NOOP, Qt
from PySide6.QtGui import (QAction, QColor, QIcon, QPainter, QPainterPath, QPen,
                           QPixmap)
from PySide6.QtWidgets import (QAbstractButton, QGridLayout, QMenu, QStyle, QStyleOptionToolButton,
                               QStylePainter, QTabBar, QToolButton, QWidget, QWidgetAction)

from ..domain.styles import RgbColor
from .theme import COLORS, RADIUS


_COLOR_NAMES = {
    "black": QT_TRANSLATE_NOOP("Colors", "Black"),
    "red": QT_TRANSLATE_NOOP("Colors", "Red"),
    "orange": QT_TRANSLATE_NOOP("Colors", "Orange"),
    "gold": QT_TRANSLATE_NOOP("Colors", "Gold"),
    "green": QT_TRANSLATE_NOOP("Colors", "Green"),
    "blue": QT_TRANSLATE_NOOP("Colors", "Blue"),
    "purple": QT_TRANSLATE_NOOP("Colors", "Purple"),
    "gray": QT_TRANSLATE_NOOP("Colors", "Gray"),
    "transparent": QT_TRANSLATE_NOOP("Colors", "Transparent"),
    "white": QT_TRANSLATE_NOOP("Colors", "White"),
    "pale-yellow": QT_TRANSLATE_NOOP("Colors", "Pale Yellow"),
    "pale-pink": QT_TRANSLATE_NOOP("Colors", "Pale Pink"),
    "pale-green": QT_TRANSLATE_NOOP("Colors", "Pale Green"),
    "pale-blue": QT_TRANSLATE_NOOP("Colors", "Pale Blue"),
    "Giallo": QT_TRANSLATE_NOOP("Colors", "Yellow"),
    "Verde": QT_TRANSLATE_NOOP("Colors", "Green"),
    "Azzurro": QT_TRANSLATE_NOOP("Colors", "Light Blue"),
    "Rosa": QT_TRANSLATE_NOOP("Colors", "Pink"),
    "Viola": QT_TRANSLATE_NOOP("Colors", "Purple"),
}


def color_name(preset: str) -> str:
    return QCoreApplication.translate("Colors", _COLOR_NAMES[preset])


class DocumentTabBar(QTabBar):
    """Paint a padded X on Qt's original close buttons, preserving their signals."""

    def tabInserted(self, index: int) -> None:
        super().tabInserted(index)
        for side in (QTabBar.ButtonPosition.LeftSide, QTabBar.ButtonPosition.RightSide):
            button = self.tabButton(index, side)
            if isinstance(button, QAbstractButton):
                button.setFixedSize(22, 22)
                label = self.tr("Close tab")
                button.setAccessibleName(label)
                button.setToolTip(label)
                button.installEventFilter(self)

    def eventFilter(self, watched, event) -> bool:
        if event.type() == QEvent.Type.Paint and isinstance(watched, QAbstractButton):
            painter = QPainter(watched)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            if watched.underMouse() or watched.hasFocus() or watched.isDown():
                painter.setPen(QColor(COLORS.focus) if watched.hasFocus() else Qt.PenStyle.NoPen)
                painter.setBrush(QColor(COLORS.pressed if watched.isDown() else COLORS.hover))
                painter.drawRoundedRect(QRectF(watched.rect()).adjusted(.5, .5, -.5, -.5),
                                        RADIUS, RADIUS)
            painter.setPen(QPen(QColor(COLORS.primary if watched.isEnabled() else COLORS.disabled),
                                1.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            center = QRectF(watched.rect()).center()
            painter.drawLine(center + QPointF(-3.5, -3.5), center + QPointF(3.5, 3.5))
            painter.drawLine(center + QPointF(-3.5, 3.5), center + QPointF(3.5, -3.5))
            painter.end()
            return True
        return super().eventFilter(watched, event)


class CenteredMenuButton(QToolButton):
    """Paint the same chevron over popup and split color controls."""

    def content_rects(self) -> tuple[QRect, QRect]:
        arrow_center = self.width() - 7
        if self.popupMode() == QToolButton.ToolButtonPopupMode.MenuButtonPopup:
            option = QStyleOptionToolButton()
            self.initStyleOption(option)
            arrow = self.style().subControlRect(QStyle.ComplexControl.CC_ToolButton, option,
                                                QStyle.SubControl.SC_ToolButtonMenu, self)
            arrow_center = arrow.center().x()
        chevron = QRect(arrow_center - 4, (self.height() - 10) // 2, 10, 10)
        content = QRect(2, 0, chevron.left() - 3, self.height())
        return content, chevron

    def paintEvent(self, event) -> None:
        painter = QStylePainter(self)
        option = QStyleOptionToolButton()
        self.initStyleOption(option)
        option.features &= ~(QStyleOptionToolButton.ToolButtonFeature.HasMenu
                             | QStyleOptionToolButton.ToolButtonFeature.Menu)
        option.icon, option.text = QIcon(), ""
        painter.drawComplexControl(QStyle.ComplexControl.CC_ToolButton, option)
        content, chevron = self.content_rects()
        if self.toolButtonStyle() == Qt.ToolButtonStyle.ToolButtonIconOnly:
            extent = min(20, content.width())
            rect = QRect(content.x(), (self.height() - extent) // 2, extent, extent)
            self.icon().paint(painter, rect, Qt.AlignmentFlag.AlignCenter,
                              QIcon.Mode.Normal if self.isEnabled() else QIcon.Mode.Disabled)
        else:
            painter.setPen(QColor(COLORS.primary if self.isEnabled() else COLORS.disabled))
            painter.drawText(content, Qt.AlignmentFlag.AlignCenter, self.text())
        icon("color-chevron", size=10).paint(
            painter, chevron, mode=QIcon.Mode.Normal if self.isEnabled() else QIcon.Mode.Disabled)


def rgb_hex(color: RgbColor | None) -> str:
    if color is None:
        return COLORS.surface
    return "#%02X%02X%02X" % (round(color.red * 255), round(color.green * 255),
                               round(color.blue * 255))


def icon(name: str, *, color: str | None = None, size: int = 20, swatch: str | None = None,
         disabled_color: str = COLORS.disabled) -> QIcon:
    """Rasterize the same line drawing at common Windows display densities."""
    result = QIcon()
    for dpr in (1.0, 1.25, 1.5, 2.0, 3.0):
        for mode, foreground in ((QIcon.Mode.Normal, color or COLORS.primary),
                                 (QIcon.Mode.Disabled, disabled_color)):
            mark = COLORS.disabled if swatch is not None and mode == QIcon.Mode.Disabled else swatch
            result.addPixmap(_line_icon_pixmap(name, foreground, size, dpr, mark), mode)
    return result


def _line_icon_pixmap(name: str, color: str, size: int, dpr: float, swatch: str | None) -> QPixmap:
    pixmap = QPixmap(round(size * dpr), round(size * dpr))
    pixmap.setDevicePixelRatio(dpr)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.scale(size / 24, size / 24)
    painter.setPen(QPen(QColor(color), 1.8, Qt.PenStyle.SolidLine,
                        Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    if name in {"minimize", "maximize", "restore", "close"}:
        pen = painter.pen()
        pen.setWidthF(1.5)
        painter.setPen(pen)
    if name == "minimize":
        painter.drawLine(5, 12, 19, 12)
    elif name in {"zoom-out", "zoom-in"}:
        pen = painter.pen()
        pen.setWidthF(2.4)
        painter.setPen(pen)
        painter.drawLine(5, 12, 19, 12)
        if name == "zoom-in":
            painter.drawLine(12, 5, 12, 19)
    elif name == "maximize":
        painter.drawRoundedRect(6, 6, 12, 12, 0.7, 0.7)
    elif name == "restore":
        painter.drawRoundedRect(5, 8, 11, 11, 0.7, 0.7)
        outline = QPainterPath()
        outline.moveTo(8, 5)
        outline.lineTo(19, 5)
        outline.lineTo(19, 16)
        painter.drawPath(outline)
    elif name == "close":
        painter.drawLine(7, 7, 17, 17)
        painter.drawLine(7, 17, 17, 7)
    elif name == "pen":
        pen = QPainterPath(QPointF(4, 16))
        pen.lineTo(5.3, 11.6)
        pen.lineTo(14.4, 2.5)
        pen.quadTo(15.4, 1.5, 16.4, 2.5)
        pen.lineTo(18.1, 4.2)
        pen.quadTo(19.1, 5.2, 18.1, 6.2)
        pen.lineTo(9, 15.3)
        pen.closeSubpath()
        pen.moveTo(12.9, 4)
        pen.lineTo(16.6, 7.7)
        pen.moveTo(3, 20)
        pen.cubicTo(7.5, 23, 12, 16.2, 16, 17.7)
        pen.quadTo(18, 19, 21, 17.5)
        painter.drawPath(pen)
    elif name == "textbox":
        painter.drawRoundedRect(3, 4, 18, 16, 3, 3)
        painter.drawLine(8, 9, 16, 9)
        painter.drawLine(12, 9, 12, 16)
    elif name == "callout":
        outline = QPainterPath(QPointF(7, 4))
        outline.lineTo(17, 4)
        outline.quadTo(20, 4, 20, 7)
        outline.lineTo(20, 12)
        outline.quadTo(20, 15, 17, 15)
        outline.lineTo(12, 15)
        outline.lineTo(6, 20)
        outline.lineTo(7, 15)
        outline.quadTo(4, 15, 4, 12)
        outline.lineTo(4, 7)
        outline.quadTo(4, 4, 7, 4)
        outline.closeSubpath()
        painter.drawPath(outline)
        painter.drawLine(8, 9, 16, 9)
    elif name == "highlight":
        marker = QPainterPath(QPointF(5.5, 16.5))
        marker.lineTo(6.5, 12)
        marker.lineTo(15.5, 3)
        marker.quadTo(16.2, 2.3, 17, 3)
        marker.lineTo(20, 6)
        marker.quadTo(20.7, 6.8, 20, 7.5)
        marker.lineTo(11, 16.5)
        marker.closeSubpath()
        marker.moveTo(7, 11.5)
        marker.lineTo(11.5, 16)
        painter.drawPath(marker)
        _paint_color_bar(painter, swatch or color)
    elif name in {"delete", "replace"}:
        _paint_struck_text(painter, show_caret=name == "replace")
    elif name == "text-color":
        painter.drawLine(7, 16, 12, 4)
        painter.drawLine(12, 4, 17, 16)
        painter.drawLine(9, 12, 15, 12)
        _paint_color_bar(painter, swatch or color)
    elif name == "bold":
        pen = painter.pen()
        pen.setWidthF(2.7)
        painter.setPen(pen)
        letter = QPainterPath(QPointF(7, 19))
        letter.lineTo(7, 5)
        letter.lineTo(13, 5)
        letter.cubicTo(18, 5, 18, 12, 13, 12)
        letter.lineTo(7, 12)
        letter.moveTo(13, 12)
        letter.cubicTo(19, 12, 19, 19, 13, 19)
        letter.lineTo(7, 19)
        painter.drawPath(letter)
    elif name == "italic":
        painter.drawLine(9, 5, 18, 5)
        painter.drawLine(14, 5, 10, 19)
        painter.drawLine(6, 19, 15, 19)
    elif name in {"fill-color", "border-color"}:
        _paint_color_square(painter, name, color, swatch)
    elif name == "color-chevron":
        pen = painter.pen()
        pen.setWidthF(2.8)
        painter.setPen(pen)
        chevron = QPainterPath(QPointF(5, 9))
        chevron.lineTo(12, 16)
        chevron.lineTo(19, 9)
        painter.drawPath(chevron)
    elif name == "open-folder":
        folder = QPainterPath(QPointF(3, 17))
        folder.lineTo(3, 7)
        folder.quadTo(3, 5, 5, 5)
        folder.lineTo(9, 5)
        folder.lineTo(12, 8)
        folder.lineTo(18, 8)
        folder.quadTo(20, 8, 20, 10)
        folder.moveTo(3, 17)
        folder.lineTo(6, 11)
        folder.lineTo(22, 11)
        folder.lineTo(19, 18)
        folder.quadTo(18.5, 19, 17, 19)
        folder.lineTo(5, 19)
        folder.quadTo(3, 19, 3, 17)
        painter.drawPath(folder)
    elif name == "layout":
        for x, y in ((4, 4), (14, 4), (4, 14), (14, 14)):
            painter.drawRoundedRect(x, y, 6, 6, 1, 1)
    elif name == "chevron-up":
        painter.drawLine(7, 14, 12, 9)
        painter.drawLine(12, 9, 17, 14)
    elif name == "chevron-down":
        painter.drawLine(7, 10, 12, 15)
        painter.drawLine(12, 15, 17, 10)
    else:
        painter.drawEllipse(6, 6, 12, 12)
    painter.end()
    return pixmap


def _paint_struck_text(painter: QPainter, *, show_caret: bool) -> None:
    painter.save()
    painter.translate(0, 0 if show_caret else 2)
    pen = painter.pen()
    pen.setWidthF(1.5)
    painter.setPen(pen)
    letters = QPainterPath()
    letters.addEllipse(QRectF(2.5, 8, 4.5, 6.5))
    letters.moveTo(7, 8)
    letters.lineTo(7, 14.5)
    letters.addEllipse(QRectF(10, 8, 4.5, 6.5))
    letters.moveTo(10, 4.5)
    letters.lineTo(10, 14.5)
    letters.moveTo(21.5, 8.8)
    letters.cubicTo(15.5, 5, 15.5, 17.5, 21.5, 13.7)
    painter.drawPath(letters)
    painter.drawLine(1, 11.2, 23, 11.2)
    if show_caret:
        caret = QPainterPath(QPointF(9, 21))
        caret.lineTo(12, 17.5)
        caret.lineTo(15, 21)
        painter.drawPath(caret)
    painter.restore()


def _paint_color_bar(painter: QPainter, color: str) -> None:
    fill = QColor(color)
    painter.setPen(QPen(QColor(COLORS.divider), .8) if fill.lightness() >= 170 else Qt.PenStyle.NoPen)
    painter.setBrush(fill)
    painter.drawRoundedRect(QRectF(4, 19.5, 16, 2.6), 1.3, 1.3)


def _paint_color_square(painter: QPainter, name: str, foreground: str, swatch: str | None) -> None:
    color = QColor(swatch or foreground)
    painter.setPen(QPen(QColor(foreground), 1.2))
    rect = QRectF(4, 4, 16, 16)
    if swatch is not None:
        if name == "fill-color":
            painter.setBrush(color)
            if color.lightness() < 170:
                painter.setPen(Qt.PenStyle.NoPen)
        else:
            if color.lightness() >= 170:
                painter.drawRoundedRect(rect.adjusted(-1.5, -1.5, 1.5, 1.5), 4, 4)
            painter.setPen(QPen(color, 2))
    painter.drawRoundedRect(rect, 3, 3)
    if swatch is None:
        painter.drawLine(6, 18, 18, 6)


def fill_swatch_icon(color: RgbColor | None, *, size: int = 20) -> QIcon:
    return icon("fill-color", size=size, swatch=rgb_hex(color) if color is not None else None)


def border_swatch_icon(color: RgbColor | None, *, size: int = 20) -> QIcon:
    return icon("border-color", size=size, swatch=rgb_hex(color) if color is not None else None)


def stroke_swatch_icon(color: RgbColor, *, size: int = 20) -> QIcon:
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setPen(QPen(QColor(rgb_hex(color)), 2.4, Qt.PenStyle.SolidLine,
                        Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
    stroke = QPainterPath()
    stroke.moveTo(3, size - 6)
    stroke.cubicTo(7, size - 12, 12, size - 2, size - 3, 5)
    painter.drawPath(stroke)
    painter.end()
    return QIcon(pixmap)


def text_color_icon(color: RgbColor, *, size: int = 20) -> QIcon:
    return icon("text-color", size=size, swatch=rgb_hex(color))


def highlight_icon(color: RgbColor | None) -> QIcon:
    return icon("highlight", swatch=rgb_hex(color) if color is not None else None)


def configure_swatch_menu(menu: QMenu, entries: tuple[tuple[str, RgbColor | None, QAction], ...],
                          *, role: str = "fill") -> None:
    """Present existing QAction choices as one reusable compact swatch grid."""
    host = QWidget(menu)
    layout = QGridLayout(host)
    layout.setContentsMargins(5, 5, 5, 5)
    layout.setSpacing(4)
    icon_for_role = {"stroke": stroke_swatch_icon, "fill": fill_swatch_icon,
                     "border": border_swatch_icon,
                     "text": text_color_icon}[role]
    for index, (_name, color, action) in enumerate(entries):
        swatch = icon_for_role(color)
        # QToolButton mirrors its default QAction. Keeping the swatch on the
        # QAction avoids a later action-state update restoring an empty icon.
        action.setIcon(swatch)
        button = QToolButton(host)
        button.setObjectName("colorControl")
        button.setProperty("swatch_role", role)
        button.setProperty("swatch_renderer", "text-color" if role == "text" else role)
        button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonIconOnly)
        button.setFixedSize(QSize(28, 28))
        button.setIconSize(QSize(20, 20))
        button.setToolTip(action.text())
        button.setAccessibleName(action.text())
        button.setDefaultAction(action)
        layout.addWidget(button, index // 4, index % 4)
    container = QWidgetAction(menu)
    container.setDefaultWidget(host)
    menu.addAction(container)
