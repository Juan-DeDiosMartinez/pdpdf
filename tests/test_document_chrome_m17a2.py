"""Focused structural coverage for the consolidated M17A.2 document chrome."""

from pathlib import Path

import pytest
from PySide6.QtCore import QEvent, QPoint, QPointF, QSize, Qt
from PySide6.QtGui import QColor, QFont, QFontInfo, QHoverEvent, QIcon, QImage, QPalette
from PySide6.QtTest import QTest
from PySide6.QtWidgets import (QAbstractButton, QApplication, QLabel, QMenuBar, QScrollBar, QStyle,
                               QStyleOptionSlider, QTabBar, QToolBar, QWidgetAction)

from pdf_annotator.app.main_window import MainWindow
from pdf_annotator.app import typography
from pdf_annotator.app.branding import ICON_PATH, WORDMARK_PATH
from pdf_annotator.app.theme import COLORS, SCROLLBAR, application_stylesheet
from pdf_annotator.viewer.layout_engine import LayoutMode
from tests.conftest import close_window_discard, wait_until
from tests.test_m6_viewer import _open
from tests.test_save_m15 import ink, submit


@pytest.fixture
def chrome_window(tmp_path: Path, localized_window_options, pdf_fixture_copy):
    first, second = tmp_path / "chrome-a.pdf", tmp_path / "chrome-b.pdf"
    pdf_fixture_copy(first)
    pdf_fixture_copy(second)
    window = MainWindow(**localized_window_options)
    window.resize(1000, 720)
    window.show()
    yield window, first, second
    close_window_discard(window)


def test_document_chrome_uses_one_menu_and_tab_row_without_legacy_toolbar(chrome_window):
    window, first, _second = chrome_window
    menu = window.chrome_menu_bar
    assert window.findChildren(QMenuBar) == [menu]
    assert window.findChildren(QTabBar) == [window.tabs.tabBar()]
    assert window.tabs.tabBar().usesScrollButtons()
    assert menu.parentWidget() is window.tabs
    assert menu.isVisible()
    assert menu.height() > 0
    assert menu.minimumHeight() > 0
    assert menu.font().family() == typography.DISPLAY_FAMILY
    for widget in (window.file_menu, window.tabs.tabBar(), window.find_bar):
        assert widget.font().family() == window.font().family()
    assert menu.cornerWidget(Qt.Corner.TopLeftCorner) is window.chrome_brand
    assert window.chrome_brand_name.accessibleName() == "pdpdf"
    wordmark = window.chrome_brand_name.pixmap()
    assert wordmark.hasAlphaChannel()
    assert wordmark.deviceIndependentSize().width() <= window.chrome_brand_name.width()
    assert QImage(str(WORDMARK_PATH)).width() >= 3 * window.chrome_brand_name.width()
    brand_icon = window.chrome_brand.findChild(QLabel, "chromeBrandIcon")
    assert brand_icon.geometry().right() < window.chrome_brand_name.geometry().left()
    for pixmap, asset in ((brand_icon.pixmap(), ICON_PATH), (wordmark, WORDMARK_PATH)):
        source = QImage(str(asset))
        assert not pixmap.isNull() and pixmap.hasAlphaChannel()
        assert abs(pixmap.width() - pixmap.height() * source.width() / source.height()) <= 2
    assert abs(brand_icon.geometry().center().y() - window.chrome_brand_name.geometry().center().y()) <= 1
    assert window.chrome_brand.isVisible()
    assert window.windowFlags() & Qt.WindowType.FramelessWindowHint
    menu_actions = {action.text(): action for action in menu.actions()}
    for title in ("File", "Edit", "View"):
        geometry = menu.actionGeometry(menu_actions[title])
        assert geometry.width() > 0 and geometry.height() > 0
        assert menu.rect().contains(geometry.center())
    assert window.chrome_brand.geometry().right() < menu.actionGeometry(menu_actions["File"]).left()
    assert [action.text() for action in menu.actions()] == ["File", "Edit", "View"]

    def assert_flat_empty_window():
        assert window.tabs.count() == 0
        pixmap = window.grab()
        image = pixmap.toImage()
        # Sample beside the welcome content, below the caption.
        x = image.width() // 4
        top = round(window.welcome.mapTo(window, QPoint()).y() * pixmap.devicePixelRatio())
        bottom = top + round(window.welcome.height() * pixmap.devicePixelRatio())
        assert all(image.pixelColor(x, y) == QColor(COLORS.canvas) for y in range(top, bottom))

    assert_flat_empty_window()
    assert window.welcome.isVisible()

    # Exercise the visible File menu rather than merely inspecting QAction
    # ownership: it must still reach the existing asynchronous open dialog.
    QTest.mouseClick(menu, Qt.MouseButton.LeftButton,
                     pos=menu.actionGeometry(menu_actions["File"]).center())
    wait_until(window.file_menu.isVisible)
    open_geometry = window.file_menu.actionGeometry(window.open_action)
    assert open_geometry.width() > 0 and open_geometry.height() > 0
    QTest.mouseClick(window.file_menu, Qt.MouseButton.LeftButton, pos=open_geometry.center())
    wait_until(lambda: window.file_dialog is not None and window.file_dialog.isVisible())
    window.file_dialog.reject()
    wait_until(lambda: window.file_dialog is None)

    session, view = _open(window, first)
    tab_bar = window.tabs.tabBar()
    assert not any(bar.windowTitle() == "Zoom" for bar in window.findChildren(QToolBar))
    assert 0 <= tab_bar.x() - (menu.x() + menu.width()) <= 4
    assert menu.isVisible() and tab_bar.isVisible()
    assert menu.height() > 0 and tab_bar.height() > 0
    menu_center = menu.mapTo(window, QPoint()).y() + menu.height() // 2
    tab_center = tab_bar.mapTo(window, QPoint()).y() + tab_bar.height() // 2
    assert abs(menu_center - tab_center) <= 2
    assert view.mapTo(window, QPoint()).y() >= tab_bar.mapTo(window, QPoint()).y() + tab_bar.height()
    assert window.annotation_palette.isVisible()
    assert window.page_count_label.text() == f"{session.page_count} pages"
    assert window.manager.request_close(session.document_id)
    wait_until(lambda: window.tabs.count() == 0)
    assert window.page_count_label.text() == ""
    assert_flat_empty_window()


def test_view_menu_owns_existing_layout_and_zoom_actions_per_active_tab(chrome_window):
    window, first, second = chrome_window
    first_session, first_view = _open(window, first)
    layout_actions = tuple(window.layout_actions.values())
    assert window.layout_group.isExclusive()
    assert all(action.isCheckable() for action in layout_actions)
    assert all(action in window.view_menu.actions() for action in layout_actions)
    assert any(isinstance(action, QWidgetAction) for action in window.view_menu.actions())

    window.layout_actions[LayoutMode.DOUBLE.value].trigger()
    assert first_view.session.ui.layout == LayoutMode.DOUBLE.value
    window.view_zoom_in_button.click()
    assert first_view.session.ui.zoom == pytest.approx(1.1)
    assert window.zoom_label.text() == "110%"

    second_session, second_view = _open(window, second)
    assert window.chrome_menu_bar.isVisible()
    assert all(window.chrome_menu_bar.actionGeometry(action).height() > 0
               for action in window.chrome_menu_bar.actions())
    assert second_view.session.ui.layout == LayoutMode.SINGLE.value
    assert window.layout_actions[LayoutMode.SINGLE.value].isChecked()
    assert window.zoom_label.text() == "100%"
    window.manager.activate(first_session.document_id)
    wait_until(lambda: window.manager.active_id == first_session.document_id)
    assert window.layout_actions[LayoutMode.DOUBLE.value].isChecked()
    assert window.zoom_label.text() == "110%"
    assert window.chrome_menu_bar.isVisible()
    assert second_session.document_revision == first_session.document_revision == 0


def test_menu_alignment_and_zoom_glyphs_follow_their_existing_hit_areas(chrome_window, app):
    window, first, _ = chrome_window
    _, view = _open(window, first)
    bar = window.chrome_menu_bar
    brand = window.chrome_brand_name
    wordmark = brand.grab().toImage()
    # The wordmark's "df" gives the baseline without the descenders of its p's.
    bottom = max(y for y in range(wordmark.height()) for x in range(2 * wordmark.width() // 3, wordmark.width())
                 if wordmark.pixelColor(x, y).lightness() < 45)
    baseline = brand.mapTo(bar, QPoint()).y() + bottom
    geometry = [bar.actionGeometry(action) for action in bar.actions()]
    for action, rect in zip(bar.actions(), geometry):
        image = bar.grab(rect).toImage()
        ink = max(y for y in range(image.height()) for x in range(image.width())
                  if image.pixelColor(x, y) == QColor(COLORS.primary))
        assert abs(ink + rect.y() - baseline) <= 1
        assert bar.actionAt(rect.center()) is action
        QTest.mouseClick(bar, Qt.MouseButton.LeftButton, pos=rect.center())
        wait_until(action.menu().isVisible)
        popup = action.menu().grab().toImage()
        assert popup.pixelColor(5, popup.height() // 2) == QColor(COLORS.app)
        action.menu().hide()
        app.processEvents()
    assert [bar.actionGeometry(action) for action in bar.actions()] == geometry
    assert window.zoom_label.palette().color(QPalette.ColorRole.WindowText) == QColor(COLORS.primary)
    minus, plus = window.view_zoom_out_button, window.view_zoom_in_button
    for button in (minus, plus):
        assert button.size() == QSize(24, 24)
        assert button.toolButtonStyle() == Qt.ToolButtonStyle.ToolButtonIconOnly
        assert button.accessibleName() and not button.icon().isNull()
    minus_glyph, plus_glyph = (button.icon().pixmap(18, 18).toImage() for button in (minus, plus))
    assert minus_glyph.pixelColor(9, 5).alpha() == 0 < plus_glyph.pixelColor(9, 5).alpha()
    plus.click()
    minus.click()
    assert window.zoom_label.text() == "100%" and view.session.ui.zoom == pytest.approx(1.0)


def test_compact_chrome_keeps_tab_switch_close_and_overflow_controls(chrome_window):
    window, first, second = chrome_window
    first_session, _first_view = _open(window, first)
    second_session, _second_view = _open(window, second)
    bar = window.tabs.tabBar()
    assert bar.tabsClosable() and bar.usesScrollButtons()
    assert bar.elideMode() == Qt.TextElideMode.ElideMiddle
    assert bar.tabToolTip(0) == first.name and bar.tabToolTip(1) == second.name
    window.resize(760, 460)
    QTest.mouseClick(bar, Qt.MouseButton.LeftButton, pos=bar.tabRect(0).center())
    wait_until(lambda: window.manager.active_id == first_session.document_id)
    assert window.tabs.currentIndex() == 0
    assert bar.tabRect(0).left() >= 0
    assert window.chrome_menu_bar.isVisible()

    close_button = bar.tabButton(1, QTabBar.ButtonPosition.RightSide)
    if close_button is None:
        close_button = bar.tabButton(1, QTabBar.ButtonPosition.LeftSide)
    assert close_button is not None
    QTest.mouseClick(close_button, Qt.MouseButton.LeftButton)
    wait_until(lambda: second_session.document_id not in window.manager.sessions)
    assert window.manager.active_id == first_session.document_id
    assert window.tabs.count() == 1


def test_annotation_sidebar_keeps_author_and_native_close_without_floating(chrome_window, monkeypatch):
    window, first, _second = chrome_window
    author = "Utente di prova 日本語"
    monkeypatch.setattr(window.manager, "_manual_author", author)
    session, view = _open(window, first)
    annotation = submit(window.manager, ink(session)).annotation
    dock = window.annotation_sidebar
    toggle = dock.toggleViewAction()
    toggle.trigger()
    wait_until(dock.isVisible)
    view.select_inventory_annotation(annotation.annotation_id.value, reveal=True)
    assert session.annotation_inventory[annotation.annotation_id.value].author == author
    QTest.keyClick(dock.list, Qt.Key.Key_Return)
    card = dock.list.itemWidget(dock.list.currentItem())
    assert card.findChild(QLabel, "annotation_author").text() == author

    assert dock.features() == dock.DockWidgetFeature.DockWidgetClosable
    float_button = dock.findChild(QAbstractButton, "qt_dockwidget_floatbutton")
    assert float_button is None or not float_button.isVisible()
    point = QPoint(30, dock.list.geometry().top() // 2)
    QTest.mouseDClick(dock, Qt.MouseButton.LeftButton, pos=point)
    QTest.mousePress(dock, Qt.MouseButton.LeftButton, pos=point)
    QTest.mouseMove(dock, point + QPoint(-80, 45))
    QTest.mouseRelease(dock, Qt.MouseButton.LeftButton, pos=point + QPoint(-80, 45))
    assert not dock.isFloating() and window.dockWidgetArea(dock) == Qt.DockWidgetArea.RightDockWidgetArea

    close = dock.findChild(QAbstractButton, "qt_dockwidget_closebutton")
    assert close.isVisible()
    QTest.mouseClick(close, Qt.MouseButton.LeftButton)
    assert not dock.isVisible()
    toggle.trigger()
    wait_until(dock.isVisible)
    assert not dock.isFloating()


def test_qt_chrome_owns_caption_controls_and_background_move(chrome_window, monkeypatch):
    window, _first, _second = chrome_window
    chrome = window.window_chrome
    handle = window.windowHandle()
    flags = handle.flags()
    assert flags & Qt.WindowType.FramelessWindowHint
    assert not flags & (Qt.WindowType.ExpandedClientAreaHint | Qt.WindowType.NoTitleBarBackgroundHint)
    assert flags & Qt.WindowType.WindowType_Mask == Qt.WindowType.Window
    assert handle.title() == "pdpdf"
    assert not window.testAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
    frame = window.grab().toImage()
    assert frame.pixelColor(frame.width() // 2, 0) == QColor(COLORS.border)
    assert frame.pixelColor(frame.width() // 2, 3) == QColor(COLORS.canvas)
    assert window.mask().isEmpty()
    assert window.tabs.mapTo(window, QPoint()).y() == chrome.RESIZE_BORDER
    assert window.tabs.cornerWidget(Qt.Corner.TopRightCorner) is chrome.controls
    assert chrome.controls.isVisible()
    for button in (chrome.minimize_button, chrome.maximize_button, chrome.close_button):
        assert button.isVisible() and button.width() == 40
        assert button.height() == window.chrome_menu_bar.height()
        assert not button.icon().isNull()
        assert button.focusPolicy() == Qt.FocusPolicy.TabFocus
        assert button.toolTip() == button.accessibleName()
        assert not chrome.is_title_area(button, button.rect().center())
        assert not chrome.is_title_area(chrome.controls, button.geometry().center())
    calls = []
    monkeypatch.setattr(handle, "startSystemMove", lambda: calls.append("move") or True)
    point = QPoint(15, chrome.controls.height() // 2)
    assert chrome.is_title_area(chrome.controls, point)
    QTest.mouseClick(chrome.controls, Qt.MouseButton.LeftButton, pos=point)
    assert calls == ["move"]
    QTest.mouseDClick(chrome.controls, Qt.MouseButton.LeftButton, pos=point)
    wait_until(window.isMaximized)
    assert chrome.maximize_button.accessibleName() == "Restore"
    assert window.contentsMargins().isNull()
    chrome.maximize_button.setFocus(Qt.FocusReason.TabFocusReason)
    QTest.keyClick(chrome.maximize_button, Qt.Key.Key_Space)
    wait_until(lambda: not window.isMaximized())
    assert window.contentsMargins().left() == chrome.RESIZE_BORDER
    QTest.mouseClick(chrome.maximize_button, Qt.MouseButton.LeftButton)
    wait_until(window.isMaximized)
    chrome.toggle_maximized()
    QTest.mouseClick(chrome.minimize_button, Qt.MouseButton.LeftButton)
    wait_until(window.isMinimized)
    handle.showNormal()
    wait_until(lambda: not window.isMinimized())
    QTest.mouseClick(chrome.close_button, Qt.MouseButton.LeftButton)
    wait_until(lambda: window.manager.is_shutdown and not window.isVisible())


def test_typography_resolves_the_bundled_families_and_weights(chrome_window):
    window, _, _ = chrome_window
    for widget, family, weight, size in (
        (window, "Source Sans 3", QFont.Weight.Normal, 14),
        (window.statusBar(), "Source Sans 3", QFont.Weight.Normal, 13),
        (window.chrome_menu_bar, "Courier Prime", QFont.Weight.Bold, 14),
        (window.welcome.open_button, "Courier Prime", QFont.Weight.Bold, 14),
        (window.welcome.findChild(QLabel, "welcomeTitle"), "Courier Prime", QFont.Weight.Bold, 26),
    ):
        font = QFontInfo(widget.font())
        assert (font.family(), font.weight(), font.pixelSize()) == (family, weight, size)


def test_welcome_button_paints_distinct_states_and_a_solid_shadow(chrome_window, app):
    window, _, _ = chrome_window
    button = window.welcome.open_button

    def pixel(x, y):
        app.processEvents()
        image = window.grab().toImage()
        point = button.mapTo(window, QPoint(x, y))
        dpr = image.devicePixelRatio()
        return image.pixelColor(int((point.x() + .5) * dpr), int((point.y() + .5) * dpr))

    QTest.mouseMove(window, QPoint(30, 80))
    button.clearFocus()
    assert pixel(8, 8) == QColor(COLORS.accent)
    assert pixel(button.width() // 2, button.height() + 1) == QColor(COLORS.border)
    button.setFocus(Qt.FocusReason.TabFocusReason)
    assert pixel(button.width() // 2, 0) == QColor(COLORS.focus)
    QTest.mouseMove(button, button.rect().center())
    assert pixel(8, 8) == QColor(COLORS.active)
    button.setDown(True)
    assert pixel(8, 8) == QColor(COLORS.pressed)
    button.setDown(False)
    QTest.mouseMove(window, QPoint(30, 80))
    button.setEnabled(False)
    assert pixel(8, 8) == QColor(COLORS.chrome)


def test_dark_caption_preserves_contrast_in_hover_focus_pressed_and_disabled(chrome_window, app):
    window, _, _ = chrome_window
    button = window.window_chrome.close_button

    def background(x, y):
        app.processEvents()
        frame = window.grab()
        point = button.mapTo(window, QPoint(x, y))
        dpr = frame.devicePixelRatio()
        return frame.toImage().pixelColor(int((point.x() + .5) * dpr), int((point.y() + .5) * dpr))

    QTest.mouseMove(window.windowHandle(), QPoint(25, 100))
    QTest.mouseMove(window.windowHandle(), button.mapTo(window, button.rect().center()))
    assert background(8, 8) == QColor(COLORS.warning_text)
    button.setFocus(Qt.FocusReason.TabFocusReason)
    assert background(button.width() // 2, 2) == QColor(COLORS.accent)
    button.setDown(True)
    assert background(8, 8) == QColor(COLORS.primary)
    button.setDown(False)
    button.setEnabled(False)
    disabled = button.icon().pixmap(QSize(20, 20), 3.0, QIcon.Mode.Disabled).toImage()
    assert any(disabled.pixelColor(x, y) == QColor(COLORS.divider)
               for y in range(disabled.height()) for x in range(disabled.width()))


def test_contextual_chrome_restores_welcome_surfaces_and_branding(chrome_window, app):
    window, path, _ = chrome_window
    menu = window.chrome_menu_bar
    caption = window.window_chrome

    def contains_color(image, color):
        return any(image.pixelColor(x, y) == QColor(color) for y in range(image.height())
                   for x in range(image.width()))

    def check_chrome(welcome):
        app.processEvents()
        QTest.mouseMove(window, QPoint(25, 100))
        expected = COLORS.app if welcome else COLORS.primary
        image = menu.grab(menu.actionGeometry(window.file_menu.menuAction())).toImage()
        assert contains_color(image, expected)
        frame = window.grab().toImage()
        dpr = frame.devicePixelRatio()
        edge_fill = COLORS.canvas
        assert frame.pixelColor(frame.width() // 2, int(3 * dpr)) == QColor(
            COLORS.canvas if welcome else COLORS.accent)
        assert frame.pixelColor(int(3 * dpr), frame.height() // 2) == QColor(edge_fill)
        assert frame.pixelColor(frame.width() - 1 - int(3 * dpr), frame.height() // 2) == QColor(edge_fill)
        assert frame.pixelColor(frame.width() // 2, frame.height() - 1 - int(3 * dpr)) == QColor(edge_fill)
        assert frame.pixelColor(frame.width() // 2, 0) == QColor(COLORS.border)
        assert frame.pixelColor(0, frame.height() // 2) == QColor(COLORS.border)
        assert frame.pixelColor(frame.width() // 2, frame.height() - 1) == QColor(COLORS.border)
        status = window.statusBar().grab().toImage()
        assert status.pixelColor(status.width() // 2, status.height() // 2) == QColor(COLORS.canvas)
        for button in (caption.minimize_button, caption.maximize_button, caption.close_button):
            assert contains_color(button.icon().pixmap(QSize(20, 20), 3.0).toImage(), expected)
        brand = window.chrome_brand_name.pixmap().toImage()
        assert contains_color(brand, COLORS.app if welcome else "#101010")
        assert not contains_color(brand, "#101010" if welcome else COLORS.app)

    check_chrome(True)
    for hint in window.welcome.findChildren(QLabel, "welcomeHint"):
        assert contains_color(hint.grab().toImage(), COLORS.app)
    logo = window.welcome.findChild(QLabel, "welcomeLogo")
    logo_image = logo.pixmap().toImage()
    wordmark_area = logo_image.copy(logo_image.width() // 2, 0,
                                    logo_image.width() // 2, logo_image.height())
    assert contains_color(wordmark_area, COLORS.app)
    assert not contains_color(wordmark_area, "#101010")
    session, view = _open(window, path)
    check_chrome(False)
    frame = window.grab().toImage()
    seam = round(window.statusBar().y() * frame.devicePixelRatio())
    gutter = round((view.viewport().mapTo(window, QPoint()).x() + 1) * frame.devicePixelRatio())
    seam_colors = [frame.pixelColor(gutter, y).name()
                   for y in range(seam - 2, seam + 3)]
    assert seam_colors == [COLORS.canvas.lower()] * 5
    assert view.frameWidth() == 0
    assert view.viewport().grab().toImage().pixelColor(0, 0) == QColor(COLORS.canvas)
    palette = window.annotation_palette
    assert palette.grab().toImage().pixelColor(4, palette.height() // 2) == QColor(COLORS.app)
    assert all(scrollbar.property("documentScrollBar") for scrollbar in
               (view.verticalScrollBar(), view.horizontalScrollBar()))
    assert contains_color(window.page_count_label.grab().toImage(), COLORS.app)
    caption.toggle_maximized()
    wait_until(window.isMaximized)
    assert window.contentsMargins().isNull()
    assert not caption.resize_edges(QPoint(0, 0))
    caption.toggle_maximized()
    wait_until(lambda: not window.isMaximized())
    check_chrome(False)
    assert window.manager.request_close(session.document_id)
    wait_until(window.welcome.isVisible)
    check_chrome(True)


@pytest.mark.parametrize("orientation", [Qt.Orientation.Vertical, Qt.Orientation.Horizontal])
def test_document_scrollbar_end_buttons_keep_geometry_and_clicks(app, orientation):
    bar = QScrollBar(orientation)
    horizontal = orientation == Qt.Orientation.Horizontal
    bar.resize(150, SCROLLBAR) if horizontal else bar.resize(SCROLLBAR, 150)
    bar.setRange(0, 100)
    bar.setPageStep(20)
    bar.setSingleStep(5)
    bar.setValue(50)
    bar.setStyleSheet(application_stylesheet())
    control = QStyle.ComplexControl.CC_ScrollBar
    parts = QStyle.SubControl
    elements = (parts.SC_ScrollBarSubLine, parts.SC_ScrollBarAddLine, parts.SC_ScrollBarSlider,
                parts.SC_ScrollBarSubPage, parts.SC_ScrollBarAddPage, parts.SC_ScrollBarGroove)

    def geometry():
        option = QStyleOptionSlider()
        bar.initStyleOption(option)
        return [bar.style().subControlRect(control, option, element, bar) for element in elements]

    def hover(point, previous):
        bar.setAttribute(Qt.WidgetAttribute.WA_UnderMouse)
        QApplication.sendEvent(bar, QHoverEvent(QEvent.Type.HoverMove, QPointF(point),
                                                QPointF(bar.mapToGlobal(point)), QPointF(previous)))

    bar.ensurePolished()
    before = geometry()
    bar.setProperty("documentScrollBar", True)
    bar.style().unpolish(bar)
    bar.style().polish(bar)
    bar.show()
    try:
        app.processEvents()
        assert geometry() == before
        track_point = QPoint(25, 3) if horizontal else QPoint(3, 25)
        hover(track_point, QPoint(-1, -1))
        app.processEvents()
        image = bar.grab().toImage()
        for index, (button, value) in enumerate(zip(before[:2], (45, 50))):
            x, y = button.left(), button.top()
            assert image.pixelColor(x, y) == QColor(COLORS.border)
            assert image.pixelColor(button.right() - 1, y + 3) == QColor(COLORS.border)
            assert image.pixelColor(x + 3, button.bottom() - 1) == QColor(COLORS.border)
            # The arrow remains visible and the corners of the face are plain ivory.
            for dx, dy in ((2, 2), (8, 2), (2, 8), (8, 8)):
                assert image.pixelColor(x + dx, y + dy) == QColor(COLORS.app)
            assert any(image.pixelColor(x + dx, y + dy) == QColor(COLORS.border)
                       for dx in range(3, 8) for dy in range(3, 8))
            option = QStyleOptionSlider()
            bar.initStyleOption(option)
            assert bar.style().hitTestComplexControl(control, option, button.center(), bar) == elements[index]
            hover(button.center(), before[2].center())
            app.processEvents()
            assert bar.grab().toImage().pixelColor(x + 2, y + 2) == QColor(COLORS.active)
            QTest.mousePress(bar, Qt.MouseButton.LeftButton, pos=button.center())
            assert bar.grab().toImage().pixelColor(x + 2, y + 2) == QColor(COLORS.pressed)
            QTest.mouseRelease(bar, Qt.MouseButton.LeftButton, pos=button.center())
            assert bar.value() == value
        assert image.pixelColor(track_point) == QColor(COLORS.canvas)
        slider_rect = before[2]
        assert image.pixelColor(slider_rect.center()) == QColor(COLORS.app)
        handle_edge = (QPoint(slider_rect.center().x(), slider_rect.top() + 1) if horizontal
                       else QPoint(slider_rect.left() + 1, slider_rect.center().y()))
        assert image.pixelColor(handle_edge) == QColor(COLORS.border)
        before_drag = bar.value()
        slider = geometry()[2].center()
        hover(slider, before[1].center())
        assert bar.grab().toImage().pixelColor(slider) == QColor(COLORS.active)
        QTest.mousePress(bar, Qt.MouseButton.LeftButton, pos=slider)
        assert bar.grab().toImage().pixelColor(slider) == QColor(COLORS.accent)
        destination = slider + (QPoint(15, 0) if horizontal else QPoint(0, 15))
        QTest.mouseMove(bar, destination)
        QTest.mouseRelease(bar, Qt.MouseButton.LeftButton, pos=destination)
        assert bar.value() > before_drag
    finally:
        bar.close()


def test_repeated_menu_clicks_never_start_a_window_move(chrome_window, monkeypatch):
    window, _first, _second = chrome_window
    menu = window.chrome_menu_bar
    moves = []
    monkeypatch.setattr(window.windowHandle(), "startSystemMove", lambda: moves.append(True) or True)
    actions = menu.actions()
    for _ in range(8):
        for action in actions:
            point = menu.actionGeometry(action).center()
            assert not window.window_chrome.is_title_area(menu, point)
            assert not window.window_chrome.is_title_area(window.tabs, menu.mapTo(window.tabs, point))
            QTest.mouseClick(menu, Qt.MouseButton.LeftButton, pos=point)
            wait_until(action.menu().isVisible)
            action.menu().hide()
    # Double-clicking interactive menu and caption children must not toggle
    # window state through propagated parent events.
    QTest.mouseDClick(menu, Qt.MouseButton.LeftButton,
                     pos=menu.actionGeometry(actions[0]).center())
    actions[0].menu().hide()
    assert not window.isMaximized() and not moves


def test_center_caption_delegates_drag_before_during_and_after_documents(chrome_window, monkeypatch):
    window, first, second = chrome_window
    handle = window.windowHandle()
    moves = []
    monkeypatch.setattr(handle, "startSystemMove", lambda: moves.append(window.isMaximized()) or True)

    def center():
        tabs = window.tabs
        menu = window.chrome_menu_bar
        # At fractional DPR the offscreen maximized desktop can put the
        # geometric midpoint inside the menu corner widget.
        point = QPoint(max(tabs.width() // 2, menu.geometry().right() + 8), menu.height() // 2)
        bar = tabs.tabBar()
        if bar.count():
            point.setX(max(point.x(), bar.mapTo(tabs, bar.tabRect(bar.count() - 1).topRight()).x() + 8))
        return tabs.mapTo(window, point)

    def drag_center(expected_count):
        assert window.tabs.count() == expected_count
        point = center()
        recent = len(moves)
        QTest.mousePress(handle, Qt.MouseButton.LeftButton, pos=point)
        QTest.mouseMove(handle, point + QPoint(24, 4))
        QTest.mouseRelease(handle, Qt.MouseButton.LeftButton, pos=point + QPoint(24, 4))
        assert moves[recent:] == [window.isMaximized()]

    drag_center(0)
    QTest.mouseClick(handle, Qt.MouseButton.LeftButton, pos=center() + QPoint(0, 90))
    assert moves == [False]  # The empty page area below the caption is not draggable.
    QTest.mouseDClick(handle, Qt.MouseButton.LeftButton, pos=center())
    wait_until(window.isMaximized)
    drag_center(0)
    QTest.mouseDClick(handle, Qt.MouseButton.LeftButton, pos=center())
    wait_until(lambda: not window.isMaximized())

    one, _view = _open(window, first)
    drag_center(1)
    two, _view = _open(window, second)
    drag_center(2)
    assert window.manager.request_close(two.document_id)
    wait_until(lambda: two.document_id not in window.manager.sessions)
    assert window.manager.request_close(one.document_id)
    wait_until(lambda: not window.manager.sessions)
    drag_center(0)


def test_tabs_and_close_clicks_never_start_a_window_move(chrome_window, monkeypatch):
    window, first, second = chrome_window
    _open(window, first)
    second_session, _view = _open(window, second)
    bar = window.tabs.tabBar()
    moves = []
    monkeypatch.setattr(window.windowHandle(), "startSystemMove", lambda: moves.append(True) or True)
    for index in (0, 1, 0, 1):
        point = bar.tabRect(index).center()
        assert not window.window_chrome.is_title_area(bar, point)
        assert not window.window_chrome.is_title_area(window.tabs, bar.mapTo(window.tabs, point))
        QTest.mouseClick(bar, Qt.MouseButton.LeftButton, pos=point)
        assert window.tabs.currentIndex() == index
    QTest.mouseDClick(bar, Qt.MouseButton.LeftButton, pos=bar.tabRect(0).center())
    assert not window.isMaximized() and not moves
    close_button = bar.tabButton(1, QTabBar.ButtonPosition.RightSide)
    assert not window.window_chrome.is_title_area(bar, close_button.geometry().center())
    QTest.mouseClick(close_button, Qt.MouseButton.LeftButton)
    wait_until(lambda: second_session.document_id not in window.manager.sessions)
    assert not moves


def test_open_menus_switch_rapidly_without_caption_input(chrome_window, monkeypatch):
    window, _first, _second = chrome_window
    menu = window.chrome_menu_bar
    moves = []
    monkeypatch.setattr(window.windowHandle(), "startSystemMove", lambda: moves.append(True) or True)
    for _ in range(5):
        for action in menu.actions():
            QTest.mouseClick(menu, Qt.MouseButton.LeftButton,
                             pos=menu.actionGeometry(action).center())
            wait_until(action.menu().isVisible)
    for action in menu.actions():
        action.menu().hide()
    assert not moves and not window.isMaximized()


@pytest.mark.parametrize("horizontal,vertical,edges", [
    (0, 0, Qt.Edge.LeftEdge | Qt.Edge.TopEdge),
    (1, 0, Qt.Edge.RightEdge | Qt.Edge.TopEdge),
    (0, 1, Qt.Edge.LeftEdge | Qt.Edge.BottomEdge),
    (1, 1, Qt.Edge.RightEdge | Qt.Edge.BottomEdge),
    (0, None, Qt.Edge.LeftEdge), (1, None, Qt.Edge.RightEdge),
    (None, 0, Qt.Edge.TopEdge), (None, 1, Qt.Edge.BottomEdge),
])
def test_frame_edges_delegate_resize_only_outside_interactive_content(
        chrome_window, monkeypatch, horizontal, vertical, edges):
    window, _first, _second = chrome_window
    chrome = window.window_chrome
    # QTest treats a null QPoint as "use widget center", so keep corner
    # coordinates one pixel inside the six-pixel frame gutter.
    point = QPoint(window.width() // 2 if horizontal is None else 1 + (window.width() - 3) * horizontal,
                   window.height() // 2 if vertical is None else 1 + (window.height() - 3) * vertical)
    assert chrome.resize_edges(point) == edges
    resize_calls = []
    monkeypatch.setattr(window.windowHandle(), "startSystemResize",
                        lambda requested: resize_calls.append(requested) or True)
    handle = window.childAt(point)
    expected_cursor = (Qt.CursorShape.SizeFDiagCursor if horizontal == vertical and horizontal is not None
                       else Qt.CursorShape.SizeBDiagCursor if horizontal is not None and vertical is not None
                       else Qt.CursorShape.SizeHorCursor if horizontal is not None
                       else Qt.CursorShape.SizeVerCursor)
    assert handle.cursor().shape() == expected_cursor
    assert window.cursor().shape() == window.tabs.cursor().shape() == Qt.CursorShape.ArrowCursor
    QTest.mouseClick(handle, Qt.MouseButton.LeftButton, pos=handle.mapFrom(window, point))
    assert resize_calls == [edges]
    assert not chrome.resize_edges(window.rect().center())
    chrome.toggle_maximized()
    assert not chrome.resize_edges(point)
    assert not handle.isVisible()


def test_annotation_dock_separator_cursor_and_drag_share_the_visible_gap(chrome_window, app):
    window, first, _ = chrome_window
    window.open_paths([str(first)])
    wait_until(lambda: bool(window._widgets))
    sidebar = window.annotation_sidebar
    sidebar.show()
    app.processEvents()
    native = window.windowHandle()
    for width in (1000, 760):
        window.resize(width, 640)
        app.processEvents()
        central = window.tabs.geometry()
        dock = sidebar.geometry()
        gap = range(central.right() + 1, dock.left())
        assert len(gap) == 7
        y = dock.center().y()
        image = window.grab().toImage()
        dpr = image.devicePixelRatio()
        center = gap[len(gap) // 2]
        physical_y = int((y + 0.5) * dpr)
        assert image.pixelColor(int((center + 0.5) * dpr), physical_y) == QColor(COLORS.border)
        for x in (center - 2, center + 2):
            assert image.pixelColor(int((x + 0.5) * dpr), physical_y) == QColor(COLORS.app)
        for x in (gap[0], gap[-1]):
            initial_width = sidebar.width()
            QTest.mouseMove(native, QPoint(x, y))
            assert window.cursor().shape() == Qt.CursorShape.SplitHCursor
            QTest.mousePress(native, Qt.MouseButton.LeftButton, pos=QPoint(x, y))
            # Finish outside the original and final separator for one drag.
            QTest.mouseMove(native, QPoint(x - 24, y))
            release = QPoint(x - 24 if x == gap[0] else x - 42, y)
            QTest.mouseRelease(native, Qt.MouseButton.LeftButton, pos=release)
            app.processEvents()
            assert sidebar.width() > initial_width
            released_width = sidebar.width()
            QTest.mouseMove(native, QPoint(x - 80, y))
            app.processEvents()
            assert sidebar.width() == released_width
            assert window.cursor().shape() == Qt.CursorShape.ArrowCursor
            window.resizeDocks([sidebar], [initial_width], Qt.Orientation.Horizontal)
            app.processEvents()
        for x in (central.right(), dock.left()):
            QTest.mouseMove(native, QPoint(x, y))
            assert window.cursor().shape() == Qt.CursorShape.ArrowCursor
    width_before_hide = sidebar.width()
    sidebar.hide()
    app.processEvents()
    QTest.mouseMove(native, QPoint(center, y))
    assert window.cursor().shape() == Qt.CursorShape.ArrowCursor
    assert window.tabs.geometry().contains(QPoint(center, y))
    sidebar.show()
    app.processEvents()
    assert sidebar.width() == width_before_hide


@pytest.mark.parametrize("filename", ["a.pdf", "Long proof filename with editorial comments and revisions.pdf"])
def test_tab_close_has_padded_unclipped_geometry(chrome_window, filename):
    window, first, _second = chrome_window
    _open(window, first)
    bar = window.tabs.tabBar()
    window.tabs.setTabText(0, filename)
    wait_until(lambda: bar.tabText(0) == filename)
    button = bar.tabButton(0, QTabBar.ButtonPosition.RightSide)
    assert button.size().width() == button.size().height() == 22
    assert bar.tabRect(0).contains(button.geometry())
    glyph_bounds = button.geometry().adjusted(7, 7, -7, -7)
    assert bar.tabRect(0).right() - glyph_bounds.right() >= 8
    assert button.height() >= 7 + 2 * 6  # Full X plus comfortable internal padding.
    assert not window.window_chrome.is_title_area(bar, bar.tabRect(0).center())
