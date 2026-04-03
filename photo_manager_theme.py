from __future__ import annotations

try:
    from .ui_theme import PALETTE, BLACK_FONT, LIGHT_FONT, PRIMARY_FONT, base_button_qss, main_window_qss, stacked_page_qss
except ImportError:
    from ui_theme import PALETTE, BLACK_FONT, LIGHT_FONT, PRIMARY_FONT, base_button_qss, main_window_qss, stacked_page_qss



def secondary_button_qss() -> str:
    return f"""
QPushButton {{
    background-color: {PALETTE.surface_soft};
    color: {PALETTE.text_dark};
    border: 1px solid rgba(85, 85, 127, 0.25);
    border-radius: 8px;
    padding: 8px 14px;
}}
QPushButton:hover {{
    background-color: #FFF4A8;
}}
QPushButton:pressed {{
    background-color: #F0E289;
}}
""".strip()



def danger_button_qss() -> str:
    return """
QPushButton {
    background-color: #B84545;
    color: white;
    border: none;
    border-radius: 8px;
    padding: 8px 14px;
}
QPushButton:hover {
    background-color: #D55555;
}
QPushButton:pressed {
    background-color: #973838;
}
""".strip()



def chip_button_qss() -> str:
    return f"""
QPushButton {{
    background-color: rgba(255, 255, 255, 0.35);
    color: {PALETTE.text_dark};
    border: 1px solid rgba(85, 85, 127, 0.25);
    border-radius: 16px;
    padding: 6px 14px;
}}
QPushButton:hover {{
    background-color: rgba(255, 255, 255, 0.6);
}}
QPushButton:checked {{
    background-color: {PALETTE.primary};
    color: {PALETTE.text_light};
    border-color: {PALETTE.primary};
}}
QPushButton:checked:hover {{
    background-color: {PALETTE.primary_hover};
}}
""".strip()



def app_stylesheet() -> str:
    return "\n\n".join(
        [
            main_window_qss(),
            stacked_page_qss(),
            f"""
QWidget {{
    font: 10pt {LIGHT_FONT};
    color: {PALETTE.text_dark};
}}
QPushButton {{
    color: {PALETTE.text_light};
}}
QPushButton:hover {{
    color: {PALETTE.text_light};
}}
QPushButton:pressed {{
    color: {PALETTE.text_light};
}}
QMainWindow#appWindow {{

    background-color: #E7E8F4;
}}
QFrame#windowCard {{
    background-color: {PALETTE.surface};
    border-radius: 24px;
}}
QFrame#titlebar {{
    border-top-left-radius: 24px;
    border-top-right-radius: 24px;
}}
QFrame#toolbarFrame {{
    background-color: {PALETTE.surface_soft};
    border-bottom: 1px solid rgba(85, 85, 127, 0.10);
}}
QFrame#panelFrame {{
    background-color: rgba(255, 255, 255, 0.48);
    border: 1px solid rgba(85, 85, 127, 0.10);
    border-radius: 18px;
}}
QFrame#summaryCard {{
    background-color: rgba(255, 255, 255, 0.35);
    border: 1px solid rgba(85, 85, 127, 0.10);
    border-radius: 14px;
}}
QFrame#listItemCard, QFrame#dateItemCard {{
    background-color: rgba(255, 255, 255, 0.52);
    border: 1px solid rgba(85, 85, 127, 0.10);
    border-radius: 14px;
}}
QFrame#listItemCard:hover, QFrame#dateItemCard:hover {{
    background-color: rgba(255, 255, 255, 0.78);
    border-color: rgba(85, 85, 127, 0.18);
}}
QLabel#windowTitle {{
    font: 63 16pt {PRIMARY_FONT};
    color: {PALETTE.text_light};
}}

QLabel#windowSubtitle {{
    color: rgba(255, 255, 255, 0.82);
    font: 10pt {LIGHT_FONT};
}}
QLabel#panelTitle {{
    font: 63 13pt {PRIMARY_FONT};
    color: {PALETTE.text_dark};
}}
QLabel#panelHint {{
    color: #666688;
    font: 9pt {LIGHT_FONT};
}}
QLabel#summaryLabel {{
    color: rgba(255, 255, 255, 0.90);
    font: 9pt {LIGHT_FONT};
}}
QFrame#titlebar QLabel {{
    color: {PALETTE.text_light};
}}

QLabel#emptyHint {{
    color: #74748F;
    padding: 24px 18px;
    border: 1px dashed rgba(85, 85, 127, 0.20);
    border-radius: 14px;
    background: rgba(255, 255, 255, 0.28);
}}
QLabel#cardTitle {{
    font: 63 11pt {PRIMARY_FONT};
    color: {PALETTE.text_dark};
}}
QLabel#cardSubtitle {{
    color: #666688;
    font: 9pt {LIGHT_FONT};
}}
QLabel#countBadge {{
    background-color: rgba(85, 85, 127, 0.10);
    color: {PALETTE.primary};
    border-radius: 10px;
    padding: 4px 10px;
    font: 9pt {BLACK_FONT};
}}
QPushButton#titleIconButton {{
    background-color: rgba(255, 255, 255, 0.18);
    color: white;
    border: none;
    border-radius: 14px;
    min-width: 28px;
    max-width: 28px;
    min-height: 28px;
    max-height: 28px;
    font: 10pt {BLACK_FONT};
}}
QPushButton#titleIconButton:hover {{
    background-color: rgba(255, 255, 255, 0.30);
}}
QPushButton#titleIconButton:pressed {{
    background-color: rgba(255, 255, 255, 0.12);
}}
QPushButton#toolbarPrimaryButton {{
    background-color: {PALETTE.primary};
    color: {PALETTE.text_light};
    border: none;
    border-radius: 8px;
    min-height: 38px;
    padding: 8px 18px;
}}
QPushButton#toolbarPrimaryButton:hover {{
    background-color: {PALETTE.primary_hover};
}}
QPushButton#toolbarPrimaryButton:pressed {{
    background-color: {PALETTE.primary_pressed};
}}

QPushButton#secondaryButton {{
    background-color: {PALETTE.surface_soft};
    color: {PALETTE.text_dark};
    border: 1px solid rgba(85, 85, 127, 0.25);
    border-radius: 8px;
    padding: 8px 14px;
}}
QPushButton#secondaryButton:hover {{
    background-color: #FFF4A8;
}}
QPushButton#secondaryButton:pressed {{
    background-color: #F0E289;
}}
QPushButton#dangerButton {{
    background-color: #B84545;
    color: white;
    border: none;
    border-radius: 8px;
    padding: 8px 14px;
}}
QPushButton#dangerButton:hover {{
    background-color: #D55555;
}}
QPushButton#dangerButton:pressed {{
    background-color: #973838;
}}
QPushButton#dangerMiniButton {{
    background-color: #B84545;
    color: white;
    border: none;
    border-radius: 7px;
    padding: 4px 8px;
    font: 9pt {LIGHT_FONT};
}}
QPushButton#dangerMiniButton:hover {{
    background-color: #D55555;
}}
QPushButton#dangerMiniButton:pressed {{
    background-color: #973838;
}}
QPushButton#chipButton {{

    background-color: rgba(255, 255, 255, 0.35);
    color: {PALETTE.text_dark};
    border: 1px solid rgba(85, 85, 127, 0.25);
    border-radius: 16px;
    padding: 6px 14px;
}}
QPushButton#chipButton:hover {{
    background-color: rgba(255, 255, 255, 0.6);
}}
QPushButton#chipButton:checked {{
    background-color: {PALETTE.primary};
    color: {PALETTE.text_light};
    border-color: {PALETTE.primary};
}}
QPushButton#itemActionButton, QPushButton#packButton {{
    background-color: {PALETTE.primary};
    color: {PALETTE.text_light};
    border: none;
    border-radius: 7px;
    padding: 4px 8px;
    font: 9pt {LIGHT_FONT};
}}

QPushButton#itemActionButton:hover, QPushButton#packButton:hover {{
    background-color: {PALETTE.primary_hover};
}}
QPushButton#itemActionButton:pressed, QPushButton#packButton:pressed {{
    background-color: {PALETTE.primary_pressed};
}}
QPushButton#ghostButton {{

    background-color: rgba(255, 255, 255, 0.45);
    color: {PALETTE.text_dark};
    border: 1px solid rgba(85, 85, 127, 0.15);
    border-radius: 7px;
    padding: 6px 12px;
}}
QPushButton#ghostButton:hover {{
    background-color: rgba(255, 255, 255, 0.72);
}}
QListWidget, QTreeWidget {{
    background-color: transparent;
    border: none;
    outline: none;
}}
QListWidget::item, QTreeWidget::item {{
    padding: 4px 0;
}}
QListWidget::item:selected, QTreeWidget::item:selected {{
    background-color: rgba(120, 114, 203, 0.18);
    color: {PALETTE.text_dark};
    border-radius: 10px;
}}
QListWidget#presetSchoolList::item {{
    padding: 8px 12px;
    margin: 2px 0;
    border: 1px solid transparent;
    border-radius: 10px;
}}
QListWidget#presetSchoolList::item:hover {{
    background-color: rgba(255, 244, 168, 0.56);
    border-color: rgba(120, 114, 203, 0.18);
}}
QListWidget#presetSchoolList::item:selected {{
    background-color: {PALETTE.primary};
    color: {PALETTE.text_light};
    border-color: {PALETTE.primary_hover};
}}
QListWidget#presetSchoolList::item:selected:hover {{
    background-color: {PALETTE.primary_hover};
    color: {PALETTE.text_light};
}}
QTreeWidget::item:hover {{
    background-color: rgba(120, 114, 203, 0.10);
    border-radius: 10px;
}}

QTreeWidget::branch:hover {{
    background: transparent;
}}
QTabWidget#schoolTabs::pane {{
    border: 1px solid rgba(85, 85, 127, 0.12);
    border-radius: 14px;
    background-color: rgba(255, 255, 255, 0.28);
    top: -1px;
}}
QTabWidget#schoolTabs QTabBar::tab {{
    background-color: rgba(255, 255, 255, 0.58);
    color: {PALETTE.text_dark};
    border: 1px solid rgba(85, 85, 127, 0.12);
    border-bottom: none;
    border-top-left-radius: 10px;
    border-top-right-radius: 10px;
    padding: 8px 16px;
    margin-right: 6px;
}}
QTabWidget#schoolTabs QTabBar::tab:selected {{
    background-color: {PALETTE.primary};
    color: {PALETTE.text_light};
}}
QTabWidget#schoolTabs QTabBar::tab:hover {{
    background-color: #FFF4A8;
}}
QTabWidget#schoolTabs QTabBar::tab:selected:hover {{
    background-color: {PALETTE.primary_hover};
    color: {PALETTE.text_light};
}}
QHeaderView::section {{



    background-color: rgba(75, 71, 127, 0.90);
    color: {PALETTE.text_light};
    border: none;
    padding: 8px;
    font: 57 9pt {PRIMARY_FONT};
}}
QScrollBar:vertical {{
    background: rgba(255, 255, 255, 0.15);
    width: 10px;
    margin: 6px 0;
    border-radius: 5px;
}}
QScrollBar::handle:vertical {{
    background: rgba(85, 85, 127, 0.45);
    min-height: 30px;
    border-radius: 5px;
}}
QScrollBar::handle:vertical:hover {{
    background: rgba(85, 85, 127, 0.62);
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical,
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
    height: 0;
    background: transparent;
}}
QSplitter::handle {{
    background-color: rgba(85, 85, 127, 0.12);
    width: 1px;
}}
QDialog {{
    background-color: {PALETTE.surface};
}}
QMessageBox QPushButton {{
    background-color: {PALETTE.surface_soft};
    color: {PALETTE.text_dark};
    border: 1px solid rgba(85, 85, 127, 0.25);
    border-radius: 8px;
    padding: 8px 14px;
    min-width: 76px;
}}
QMessageBox QPushButton:hover {{
    background-color: #FFF4A8;
    color: {PALETTE.text_dark};
}}
QMessageBox QPushButton:pressed {{
    background-color: #F0E289;
    color: {PALETTE.text_dark};
}}
QCalendarWidget QWidget#qt_calendar_navigationbar {{

    background-color: {PALETTE.navbar_deep};
}}
QCalendarWidget QToolButton {{
    color: {PALETTE.text_light};
    background: transparent;
    border: none;
    padding: 6px;
}}
QCalendarWidget QTableView {{
    alternate-background-color: rgba(120, 114, 203, 0.10);
    selection-background-color: #FFF8AE;
    selection-color: {PALETTE.text_dark};
    background-color: {PALETTE.surface_soft};
    color: {PALETTE.text_dark};
}}
QCalendarWidget QTableView QHeaderView::section {{
    background-color: {PALETTE.navbar};
    color: {PALETTE.text_light};
    border: none;
    padding: 6px 0;
    font: 57 9pt {PRIMARY_FONT};
}}
QCalendarWidget QAbstractItemView:disabled {{
    color: rgba(128, 128, 128, 0.88);
}}
QCalendarWidget QMenu {{
    background-color: white;
}}
QCalendarWidget QSpinBox {{
    background: white;
    color: {PALETTE.text_dark};
}}

""".strip(),
        ]
    )


__all__ = [
    "secondary_button_qss",
    "danger_button_qss",
    "chip_button_qss",
    "app_stylesheet",
    "base_button_qss",
]
