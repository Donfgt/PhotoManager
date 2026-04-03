from dataclasses import dataclass



@dataclass(frozen=True)
class SalesPalette:
    titlebar: str = "#55557F"
    navbar: str = "#4856AF"
    navbar_deep: str = "#4B477F"
    navbar_item: str = "#7872CB"
    workarea: str = "#F5FFD5"
    surface: str = "#FFFDE1"
    surface_soft: str = "#FFFAC7"
    dialog_deep: str = "#1A055E"
    overlay: str = "rgba(0, 0, 0, 0.8)"
    primary: str = "#55557F"
    primary_hover: str = "#6A6AA0"
    primary_focus: str = "#8989CC"
    primary_pressed: str = "#48486B"
    text_light: str = "#FFFFFF"
    text_soft: str = "#F4F4E6"
    text_dark: str = "#47476A"
    gold: str = "#FFD700"
    border: str = "#CCCCCC"
    shadow: str = "rgba(0, 0, 0, 160)"
    selection_start: str = "#3498DB"
    selection_end: str = "#2980B9"


PALETTE = SalesPalette()
PRIMARY_FONT = '"阿里巴巴普惠体 2.0 65 Medium"'
TITLE_FONT = '"方正姚体"'
BLACK_FONT = '"黑体"'
LIGHT_FONT = '"微软雅黑 Light"'


def base_button_qss(background: str = PALETTE.primary, text_color: str = PALETTE.text_light, radius: int = 7) -> str:
    return f"""
QPushButton {{
    background-color: {background};
    color: {text_color};
    border: none;
    border-radius: {radius}px;
    padding: 8px 14px;
}}
QPushButton:hover {{
    background-color: {PALETTE.primary_hover};
}}
QPushButton:pressed {{
    padding-top: 5px;
    padding-left: 5px;
    background-color: {PALETTE.primary_pressed};
}}
QPushButton:disabled {{
    background-color: #B8B8C6;
    color: #EFEFEF;
}}
""".strip()


def underline_input_qss() -> str:
    return f"""
QLineEdit {{
    background-color: rgba(255, 255, 255, 0);
    border: none;
    border-bottom: 1px solid {PALETTE.primary};
    padding: 6px 4px;
    color: {PALETTE.text_dark};
}}
QLineEdit:focus {{
    border-bottom: 2px solid {PALETTE.primary_focus};
}}
""".strip()


def spin_box_qss() -> str:
    return """
QSpinBox, QDoubleSpinBox {
    border: 1px solid #ccc;
    border-radius: 4px;
    padding: 2px 6px;
    font-size: 14px;
    background: white;
}
QSpinBox::up-button, QSpinBox::down-button,
QDoubleSpinBox::up-button, QDoubleSpinBox::down-button {
    width: 20px;
    background: #f0f0f0;
}
QSpinBox:hover, QDoubleSpinBox:hover {
    border-color: #66afe9;
}
""".strip()


def date_edit_qss() -> str:
    return f"""
QDateEdit, QDateTimeEdit {{
    border: 1px solid #ccc;
    border-radius: 4px;
    padding: 2px 6px;
    min-width: 100px;
    background: white;
}}
QDateEdit::drop-down, QDateTimeEdit::drop-down {{
    width: 24px;
    border-left: 1px solid #ddd;
}}
QCalendarWidget #qt_calendar_navigationbar {{
    background-color: {PALETTE.navbar_deep};
}}
QCalendarWidget QTableView {{
    alternate-background-color: {PALETTE.navbar};
    selection-background-color: #FFF8AE;
    background-color: {PALETTE.surface_soft};
}}
""".strip()


def combo_box_qss() -> str:
    return f"""
QComboBox {{
    border: 1px solid #ccc;
    border-radius: 4px;
    padding: 6px 10px;
    background: white;
    color: {PALETTE.text_dark};
}}
QComboBox::drop-down {{
    width: 24px;
    border-left: 1px solid #ddd;
}}
QComboBox QAbstractItemView {{
    selection-background-color: {PALETTE.surface_soft};
    selection-color: {PALETTE.text_dark};
    background: white;
}}
""".strip()


def table_view_qss() -> str:
    return f"""
QTableView {{
    gridline-color: transparent;
    border-right: none;
    background-color: transparent;
    alternate-background-color: rgba(255, 255, 255, 0.35);
}}
QTableView::item {{
    border-right: none;
    padding: 6px;
}}
QTableView::item:selected {{
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                 stop:0 {PALETTE.selection_start}, stop:1 {PALETTE.selection_end});
    color: black;
    border: none;
    font-weight: bold;
}}
QHeaderView::section {{
    background-color: {PALETTE.navbar_deep};
    color: {PALETTE.text_light};
    border: none;
    padding: 8px;
    font: 57 9pt {PRIMARY_FONT};
}}
""".strip()


def login_window_qss() -> str:
    return f"""
QPushButton {{
    border: none;
}}
QPushButton:hover {{
    padding-top: 2px;
    padding-left: 5px;
}}
QPushButton:pressed {{
    padding-top: 5px;
    padding-left: 5px;
}}
#loginLeft {{
    background-color: {PALETTE.navbar};
    border-radius: 20px;
}}
#rightLogin {{
    background-color: {PALETTE.surface};
    border-radius: 20px;
}}
QMessageBox {{
    border-radius: 20px;
}}
""".strip()


def stacked_page_qss() -> str:
    return "\n\n".join([
        underline_input_qss(),
        base_button_qss(),
        table_view_qss(),
        spin_box_qss(),
        date_edit_qss(),
        combo_box_qss(),
    ])


def main_window_qss() -> str:
    return f"""
#titlebar {{
    background-color: {PALETTE.titlebar};
}}
#navbar {{
    background-color: {PALETTE.navbar};
}}
#workarea {{
    background-color: {PALETTE.workarea};
}}
QToolBox::tab {{
    border: none;
    background: transparent;
    padding-left: 17px;
}}
QToolBox::tab:hover, QToolBox::tab:selected {{
    border: none;
}}
QToolTip {{
    color: {PALETTE.text_dark};
}}
QPushButton:hover {{
    padding-top: 2px;
    padding-left: 5px;
}}
QPushButton:pressed {{
    padding-top: 5px;
    padding-left: 5px;
}}
""".strip()


def team_dialog_qss() -> str:
    return f"""
QPushButton {{
    background-color: {PALETTE.primary};
    color: {PALETTE.text_light};
    border-radius: 7px;
    font: 9pt {BLACK_FONT};
}}
QPushButton:pressed {{
    padding-top: 5px;
    padding-left: 5px;
    background-color: #020027;
}}
QFrame {{
    background-color: {PALETTE.dialog_deep};
    border-radius: 18px;
}}
QTabWidget::pane {{
    border: none;
}}
QTabBar::tab {{
    background: {PALETTE.surface_soft};
    padding: 8px 14px;
    margin-right: 4px;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
}}
QTabBar::tab:selected {{
    background: {PALETTE.gold};
    color: #1F1F1F;
}}
QTextBrowser {{
    background-color: {PALETTE.surface_soft};
    border-radius: 10px;
    padding: 10px;
}}
""".strip()


def title_label_qss() -> str:
    return f'font-size: 36px; font-weight: bold; color: {PALETTE.gold}; margin: 30px 0;'


def credits_role_qss() -> str:
    return 'font-size: 24px; color: #FFFFFF; margin-top: 20px;'


def credits_name_qss(major: bool = True) -> str:
    size = 28 if major else 18
    return f'font-size: {size}px; color: {PALETTE.gold}; margin-bottom: 10px;'


def chart_colors() -> list[str]:

    return [
        "#4B477F",
        "#4856AF",
        "#7872CB",
        "#3498DB",
        "#2C7FB8",
        "#FFD700",
        "#FFF8AE",
    ]


def style_catalog() -> dict[str, str]:

    return {
        "login_window": login_window_qss(),
        "main_window": main_window_qss(),
        "stacked_page": stacked_page_qss(),
        "team_dialog": team_dialog_qss(),
        "button": base_button_qss(),
        "underline_input": underline_input_qss(),
        "table_view": table_view_qss(),
        "spin_box": spin_box_qss(),
        "date_edit": date_edit_qss(),
        "combo_box": combo_box_qss(),
    }


__all__ = [
    "SalesPalette",
    "PALETTE",
    "PRIMARY_FONT",
    "TITLE_FONT",
    "BLACK_FONT",
    "LIGHT_FONT",
    "base_button_qss",
    "underline_input_qss",
    "spin_box_qss",
    "date_edit_qss",
    "combo_box_qss",
    "table_view_qss",
    "login_window_qss",
    "stacked_page_qss",
    "main_window_qss",
    "team_dialog_qss",
    "title_label_qss",
    "credits_role_qss",
    "credits_name_qss",
    "chart_colors",
    "style_catalog",
]
