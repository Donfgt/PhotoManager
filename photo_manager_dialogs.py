from __future__ import annotations

from datetime import date

from PyQt5 import QtCore, QtWidgets

try:
    from .photo_manager_models import SchoolPlan, SchoolPreset, format_month_day
    from .photo_manager_services import TemplateService
    from .photo_manager_widgets import DateListItemWidget, WeekdaySelector
    from .ui_interactions import set_pointing_cursor
except ImportError:
    from photo_manager_models import SchoolPlan, SchoolPreset, format_month_day
    from photo_manager_services import TemplateService
    from photo_manager_widgets import DateListItemWidget, WeekdaySelector
    from ui_interactions import set_pointing_cursor


class SchoolPresetDialog(QtWidgets.QDialog):
    DELETE_RESULT = 2

    def __init__(self, preset: SchoolPreset | None = None, parent: QtWidgets.QWidget | None = None):
        super().__init__(parent)
        self.preset = preset
        self.setWindowTitle("预设学校")
        self.resize(460, 320)

        root_layout = QtWidgets.QVBoxLayout(self)
        root_layout.setContentsMargins(22, 22, 22, 22)
        root_layout.setSpacing(16)

        title = QtWidgets.QLabel("预设学校", self)
        title.setObjectName("panelTitle")
        hint = QtWidgets.QLabel("填写学校名称并勾选固定上课时间，后续可继续编辑。", self)
        hint.setObjectName("panelHint")
        hint.setWordWrap(True)

        root_layout.addWidget(title)
        root_layout.addWidget(hint)

        form_layout = QtWidgets.QFormLayout()
        form_layout.setLabelAlignment(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
        form_layout.setHorizontalSpacing(14)
        form_layout.setVerticalSpacing(14)

        self.name_input = QtWidgets.QLineEdit(self)
        self.name_input.setPlaceholderText("例如：树德实验中学")
        form_layout.addRow("学校名称", self.name_input)

        self.weekday_selector = WeekdaySelector(self)
        form_layout.addRow("上课时间", self.weekday_selector)

        root_layout.addLayout(form_layout)
        root_layout.addStretch(1)

        button_layout = QtWidgets.QHBoxLayout()
        button_layout.setSpacing(10)

        self.delete_button = QtWidgets.QPushButton("删除学校", self)
        self.delete_button.setObjectName("dangerButton")
        self.delete_button.setVisible(preset is not None)
        self.delete_button.clicked.connect(self._delete_current)

        self.cancel_button = QtWidgets.QPushButton("取消", self)
        self.cancel_button.setObjectName("secondaryButton")
        self.cancel_button.clicked.connect(self.reject)

        self.confirm_button = QtWidgets.QPushButton("确认", self)
        self.confirm_button.clicked.connect(self.accept)

        button_layout.addWidget(self.delete_button)
        button_layout.addStretch(1)
        button_layout.addWidget(self.cancel_button)
        button_layout.addWidget(self.confirm_button)
        root_layout.addLayout(button_layout)

        set_pointing_cursor(self.delete_button, self.cancel_button, self.confirm_button)

        if preset is not None:
            self.name_input.setText(preset.name)
            self.weekday_selector.set_selected_weekdays(preset.weekdays)
            self.confirm_button.setText("保存修改")

    def accept(self) -> None:
        if not self.name_input.text().strip():
            QtWidgets.QMessageBox.warning(self, "提示", "请输入学校名称。")
            return
        if not self.weekday_selector.selected_weekdays():
            QtWidgets.QMessageBox.warning(self, "提示", "请至少选择一个上课时间。")
            return
        super().accept()

    def build_preset(self) -> SchoolPreset:
        if self.preset is None:
            return SchoolPreset.create(self.name_input.text().strip(), self.weekday_selector.selected_weekdays())
        self.preset.name = self.name_input.text().strip()
        self.preset.weekdays = self.weekday_selector.selected_weekdays()
        return self.preset

    def _delete_current(self) -> None:
        answer = QtWidgets.QMessageBox.question(self, "确认删除", "删除后该学校预设将从列表中移除，是否继续？")
        if answer == QtWidgets.QMessageBox.Yes:
            self.done(self.DELETE_RESULT)


class AddDateDialog(QtWidgets.QDialog):
    def __init__(self, year: int, month: int, parent: QtWidgets.QWidget | None = None):
        super().__init__(parent)
        self.year = year
        self.month = month
        self.selected_date: date | None = None
        self.setWindowTitle("添加日期")
        self.resize(430, 410)

        root_layout = QtWidgets.QVBoxLayout(self)
        root_layout.setContentsMargins(18, 18, 18, 18)
        root_layout.setSpacing(12)

        button_layout = QtWidgets.QHBoxLayout()
        button_layout.setSpacing(10)
        button_layout.addStretch(1)

        self.cancel_button = QtWidgets.QPushButton("取消", self)
        self.cancel_button.setObjectName("secondaryButton")
        self.cancel_button.clicked.connect(self.reject)
        self.confirm_button = QtWidgets.QPushButton("确认", self)
        self.confirm_button.clicked.connect(self.accept)
        button_layout.addWidget(self.cancel_button)
        button_layout.addWidget(self.confirm_button)
        root_layout.addLayout(button_layout)

        title = QtWidgets.QLabel(f"选择 {year} 年 {month} 月日期", self)
        title.setObjectName("panelTitle")
        hint = QtWidgets.QLabel("单击日期后可点击确认，双击日期可直接添加并关闭。", self)
        hint.setObjectName("panelHint")
        hint.setWordWrap(True)
        root_layout.addWidget(title)
        root_layout.addWidget(hint)

        self.calendar = QtWidgets.QCalendarWidget(self)
        self.calendar.setGridVisible(True)
        min_date = QtCore.QDate(year, month, 1)
        max_date = QtCore.QDate(year, month, min_date.daysInMonth())
        self.calendar.setMinimumDate(min_date)
        self.calendar.setMaximumDate(max_date)
        self.calendar.setSelectedDate(min_date)
        self.calendar.clicked.connect(self._select_date)
        self.calendar.activated.connect(self._activate_date)
        root_layout.addWidget(self.calendar, 1)

        set_pointing_cursor(self.cancel_button, self.confirm_button)
        self.selected_date = min_date.toPyDate()

    def accept(self) -> None:
        selected_date = self.calendar.selectedDate().toPyDate()
        if selected_date.year != self.year or selected_date.month != self.month:
            QtWidgets.QMessageBox.warning(self, "提示", "请选择当前月份中的日期。")
            return
        self.selected_date = selected_date
        super().accept()

    def _select_date(self, selected: QtCore.QDate) -> None:
        self.selected_date = selected.toPyDate()

    def _activate_date(self, selected: QtCore.QDate) -> None:
        self.selected_date = selected.toPyDate()
        self.accept()


class AddSchoolDirectoryDialog(QtWidgets.QDialog):
    def __init__(self, presets: list[SchoolPreset], parent: QtWidgets.QWidget | None = None):
        super().__init__(parent)
        self.presets = presets
        self.selected_preset: SchoolPreset | None = None
        self.setWindowTitle("添加学校目录")
        self.resize(480, 420)

        root_layout = QtWidgets.QVBoxLayout(self)
        root_layout.setContentsMargins(22, 22, 22, 22)
        root_layout.setSpacing(16)

        title = QtWidgets.QLabel("添加学校目录", self)
        title.setObjectName("panelTitle")
        hint = QtWidgets.QLabel("选择一个学校预设，确认后会自动创建该学校目录及其所有日期子目录。", self)
        hint.setObjectName("panelHint")
        hint.setWordWrap(True)
        root_layout.addWidget(title)
        root_layout.addWidget(hint)

        self.school_list = QtWidgets.QListWidget(self)
        self.school_list.setObjectName("presetSchoolList")
        self.school_list.setSelectionMode(QtWidgets.QAbstractItemView.SingleSelection)

        self.school_list.setAlternatingRowColors(False)
        for preset in self.presets:
            item = QtWidgets.QListWidgetItem(preset.display_name)
            item.setData(QtCore.Qt.UserRole, preset.preset_id)
            item.setToolTip(f"{preset.name}\n{preset.weekday_text}")
            self.school_list.addItem(item)
        self.school_list.clearSelection()
        self.school_list.setCurrentIndex(QtCore.QModelIndex())
        root_layout.addWidget(self.school_list, 1)


        button_layout = QtWidgets.QHBoxLayout()
        button_layout.setSpacing(10)
        button_layout.addStretch(1)
        self.cancel_button = QtWidgets.QPushButton("取消", self)
        self.cancel_button.setObjectName("secondaryButton")
        self.cancel_button.clicked.connect(self.reject)
        self.confirm_button = QtWidgets.QPushButton("确认", self)
        self.confirm_button.clicked.connect(self.accept)
        button_layout.addWidget(self.cancel_button)
        button_layout.addWidget(self.confirm_button)
        root_layout.addLayout(button_layout)

        set_pointing_cursor(self.school_list, self.school_list.viewport(), self.cancel_button, self.confirm_button)


    def accept(self) -> None:
        selected_items = self.school_list.selectedItems()
        if not selected_items:
            QtWidgets.QMessageBox.warning(self, "提示", "请选择一个学校预设。")
            return

        current_item = selected_items[0]
        preset_id = current_item.data(QtCore.Qt.UserRole)
        self.selected_preset = next((preset for preset in self.presets if preset.preset_id == preset_id), None)
        if self.selected_preset is None:
            QtWidgets.QMessageBox.warning(self, "提示", "未找到所选学校，请重新选择。")
            return
        super().accept()



class SchoolDatesEditorWidget(QtWidgets.QWidget):
    def __init__(self, preset: SchoolPreset, parent: QtWidgets.QWidget | None = None):
        super().__init__(parent)
        self.preset = preset
        self.owner_name = ""
        self.year = 0
        self.month = 0
        self.selected_dates: list[date] = []

        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(10, 12, 10, 12)
        layout.setSpacing(14)

        self.summary_card = QtWidgets.QFrame(self)
        self.summary_card.setObjectName("summaryCard")
        summary_layout = QtWidgets.QVBoxLayout(self.summary_card)
        summary_layout.setContentsMargins(16, 14, 16, 14)
        summary_layout.setSpacing(6)

        self.summary_owner = QtWidgets.QLabel(self.summary_card)
        self.summary_school = QtWidgets.QLabel(self.summary_card)
        self.summary_path = QtWidgets.QLabel(self.summary_card)
        for label in (self.summary_owner, self.summary_school, self.summary_path):
            label.setObjectName("cardSubtitle")
            label.setWordWrap(True)
            summary_layout.addWidget(label)
        layout.addWidget(self.summary_card)

        tools_layout = QtWidgets.QHBoxLayout()
        tools_layout.setSpacing(10)
        info_label = QtWidgets.QLabel("自动推算出的日期如下，你可以继续增删。", self)
        info_label.setObjectName("panelHint")
        self.add_date_button = QtWidgets.QPushButton("新增日期", self)
        self.add_date_button.setObjectName("secondaryButton")
        self.add_date_button.clicked.connect(self._add_date)
        tools_layout.addWidget(info_label)
        tools_layout.addStretch(1)
        tools_layout.addWidget(self.add_date_button)
        layout.addLayout(tools_layout)

        self.date_list = QtWidgets.QListWidget(self)
        self.date_list.setSpacing(8)
        self.date_list.setSelectionMode(QtWidgets.QAbstractItemView.NoSelection)
        layout.addWidget(self.date_list, 1)

        set_pointing_cursor(self.add_date_button)

    def set_context(self, owner_name: str, year: int, month: int, selected_dates: list[date]) -> None:
        self.owner_name = owner_name
        self.year = year
        self.month = month
        self.selected_dates = sorted({target_date for target_date in selected_dates})
        self._refresh_summary()
        self._refresh_date_list()

    def build_plan(self) -> SchoolPlan:
        return SchoolPlan(preset=self.preset, dates=list(self.selected_dates))

    def _refresh_summary(self) -> None:
        bundle_name = TemplateService.bundle_name(self.owner_name, self.year, self.month)
        self.summary_owner.setText(f"姓名：{self.owner_name}")
        self.summary_school.setText(f"学校：{self.preset.display_name}")
        self.summary_path.setText(f"将创建到：templates/{bundle_name}/{self.preset.name}")


    def _refresh_date_list(self) -> None:
        self.selected_dates = sorted({target_date for target_date in self.selected_dates})
        self.date_list.clear()
        for target_date in self.selected_dates:
            item = QtWidgets.QListWidgetItem()
            item.setSizeHint(QtCore.QSize(0, 58))
            widget = DateListItemWidget(target_date, self.date_list)
            widget.remove_requested.connect(self._remove_date)
            self.date_list.addItem(item)
            self.date_list.setItemWidget(item, widget)

    def _remove_date(self, date_text: str) -> None:
        self.selected_dates = [target_date for target_date in self.selected_dates if format_month_day(target_date) != date_text]
        self._refresh_date_list()

    def _add_date(self) -> None:
        dialog = AddDateDialog(self.year, self.month, self)
        if dialog.exec_() != QtWidgets.QDialog.Accepted or dialog.selected_date is None:
            return
        if dialog.selected_date in self.selected_dates:
            QtWidgets.QMessageBox.information(self, "提示", "该日期已存在，无需重复添加。")
            return
        self.selected_dates.append(dialog.selected_date)
        self._refresh_date_list()


class CreateTemplateDialog(QtWidgets.QDialog):
    def __init__(
        self,
        presets: list[SchoolPreset],
        owner_name: str = "",
        parent: QtWidgets.QWidget | None = None,
    ):
        super().__init__(parent)
        self.presets = presets
        self.selected_presets: list[SchoolPreset] = []
        self.school_editors: list[SchoolDatesEditorWidget] = []
        self.setWindowTitle("创建目录")
        self.resize(760, 660)

        root_layout = QtWidgets.QVBoxLayout(self)
        root_layout.setContentsMargins(22, 22, 22, 22)
        root_layout.setSpacing(16)

        self.title_label = QtWidgets.QLabel("创建拍照目录", self)
        self.title_label.setObjectName("panelTitle")
        self.subtitle_label = QtWidgets.QLabel("先选择学校与年月，再按学校分别微调实际上课日期。", self)
        self.subtitle_label.setObjectName("panelHint")
        root_layout.addWidget(self.title_label)
        root_layout.addWidget(self.subtitle_label)

        self.stacked_widget = QtWidgets.QStackedWidget(self)
        self.page_basic = QtWidgets.QWidget(self)
        self.page_dates = QtWidgets.QWidget(self)
        self.stacked_widget.addWidget(self.page_basic)
        self.stacked_widget.addWidget(self.page_dates)
        root_layout.addWidget(self.stacked_widget, 1)

        self._build_basic_page(owner_name)
        self._build_dates_page()

    def _build_basic_page(self, owner_name: str) -> None:
        layout = QtWidgets.QVBoxLayout(self.page_basic)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(16)

        form_layout = QtWidgets.QFormLayout()
        form_layout.setLabelAlignment(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
        form_layout.setHorizontalSpacing(14)
        form_layout.setVerticalSpacing(16)

        self.owner_input = QtWidgets.QLineEdit(self.page_basic)
        self.owner_input.setPlaceholderText("请输入姓名，例如：何正")
        self.owner_input.setText(owner_name)
        form_layout.addRow("你的名字", self.owner_input)


        year_month_widget = QtWidgets.QWidget(self.page_basic)
        year_month_layout = QtWidgets.QHBoxLayout(year_month_widget)
        year_month_layout.setContentsMargins(0, 0, 0, 0)
        year_month_layout.setSpacing(10)

        today = QtCore.QDate.currentDate()
        self.year_spin = QtWidgets.QSpinBox(year_month_widget)
        self.year_spin.setRange(2020, 2099)
        self.year_spin.setValue(today.year())
        self.year_spin.setSuffix(" 年")

        self.month_spin = QtWidgets.QSpinBox(year_month_widget)
        self.month_spin.setRange(1, 12)
        self.month_spin.setValue(today.month())
        self.month_spin.setSuffix(" 月")

        year_month_layout.addWidget(self.year_spin)
        year_month_layout.addWidget(self.month_spin)
        year_month_layout.addStretch(1)
        form_layout.addRow("年月", year_month_widget)
        layout.addLayout(form_layout)

        list_hint = QtWidgets.QLabel("可多选学校预设，下一步会按学校分别提供日期编辑页签。", self.page_basic)
        list_hint.setObjectName("panelHint")
        layout.addWidget(list_hint)

        self.school_list = QtWidgets.QListWidget(self.page_basic)
        self.school_list.setObjectName("presetSchoolList")
        self.school_list.setSelectionMode(QtWidgets.QAbstractItemView.MultiSelection)

        self.school_list.setAlternatingRowColors(False)
        for preset in self.presets:
            item = QtWidgets.QListWidgetItem(preset.display_name)
            item.setData(QtCore.Qt.UserRole, preset.preset_id)
            item.setToolTip(f"{preset.name}\n{preset.weekday_text}")
            self.school_list.addItem(item)
        self.school_list.clearSelection()
        self.school_list.setCurrentIndex(QtCore.QModelIndex())
        layout.addWidget(self.school_list, 1)


        button_layout = QtWidgets.QHBoxLayout()
        button_layout.setSpacing(10)
        self.cancel_basic_button = QtWidgets.QPushButton("取消", self.page_basic)
        self.cancel_basic_button.setObjectName("secondaryButton")
        self.next_button = QtWidgets.QPushButton("下一步", self.page_basic)
        self.next_button.clicked.connect(self._go_to_dates_page)
        self.cancel_basic_button.clicked.connect(self.reject)
        button_layout.addStretch(1)
        button_layout.addWidget(self.cancel_basic_button)
        button_layout.addWidget(self.next_button)
        layout.addLayout(button_layout)

        set_pointing_cursor(self.school_list, self.school_list.viewport(), self.cancel_basic_button, self.next_button)


    def _build_dates_page(self) -> None:
        layout = QtWidgets.QVBoxLayout(self.page_dates)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(14)

        hint = QtWidgets.QLabel("每个学校各自拥有一个日期编辑标签页，修改完成后统一创建。", self.page_dates)
        hint.setObjectName("panelHint")
        hint.setWordWrap(True)
        layout.addWidget(hint)

        self.school_tabs = QtWidgets.QTabWidget(self.page_dates)
        self.school_tabs.setObjectName("schoolTabs")
        layout.addWidget(self.school_tabs, 1)

        button_layout = QtWidgets.QHBoxLayout()
        button_layout.setSpacing(10)
        self.back_button = QtWidgets.QPushButton("上一步", self.page_dates)
        self.back_button.setObjectName("secondaryButton")
        self.back_button.clicked.connect(lambda: self.stacked_widget.setCurrentWidget(self.page_basic))
        self.confirm_create_button = QtWidgets.QPushButton("确认创建", self.page_dates)
        self.confirm_create_button.clicked.connect(self._confirm_create)
        button_layout.addStretch(1)
        button_layout.addWidget(self.back_button)
        button_layout.addWidget(self.confirm_create_button)
        layout.addLayout(button_layout)

        set_pointing_cursor(self.back_button, self.confirm_create_button)

    def _go_to_dates_page(self) -> None:
        owner_name = self.owner_input.text().strip()
        if not owner_name:
            QtWidgets.QMessageBox.warning(self, "提示", "请输入姓名。")
            return


        selected_items = self.school_list.selectedItems()
        if not selected_items:
            QtWidgets.QMessageBox.warning(self, "提示", "请至少选择一个学校预设。")
            return

        preset_map = {preset.preset_id: preset for preset in self.presets}
        selected_presets: list[SchoolPreset] = []
        for item in selected_items:
            preset_id = item.data(QtCore.Qt.UserRole)
            preset = preset_map.get(preset_id)
            if preset is not None:
                selected_presets.append(preset)
        if not selected_presets:
            QtWidgets.QMessageBox.warning(self, "提示", "未找到所选学校，请重新选择。")
            return

        year = self.year_spin.value()
        month = self.month_spin.value()
        self._rebuild_school_tabs(owner_name, year, month, selected_presets)
        self.stacked_widget.setCurrentWidget(self.page_dates)

    def _rebuild_school_tabs(self, owner_name: str, year: int, month: int, presets: list[SchoolPreset]) -> None:
        self.school_tabs.clear()
        self.school_editors.clear()
        self.selected_presets = list(presets)

        for preset in presets:
            editor = SchoolDatesEditorWidget(preset, self.school_tabs)
            default_dates = TemplateService.generate_class_dates(year, month, preset.weekdays)
            editor.set_context(owner_name, year, month, default_dates)
            self.school_tabs.addTab(editor, preset.name)
            self.school_editors.append(editor)

    def _confirm_create(self) -> None:
        if not self.school_editors:
            QtWidgets.QMessageBox.warning(self, "提示", "请先选择至少一个学校。")
            return

        for index, editor in enumerate(self.school_editors):
            if not editor.selected_dates:
                self.school_tabs.setCurrentIndex(index)
                QtWidgets.QMessageBox.warning(self, "提示", f"学校 {editor.preset.name} 至少需要保留一个日期后再创建。")
                return
        self.accept()

    def result_payload(self) -> dict:
        return {
            "owner_name": self.owner_input.text().strip(),
            "year": self.year_spin.value(),
            "month": self.month_spin.value(),
            "plans": [editor.build_plan() for editor in self.school_editors],
        }


__all__ = [
    "SchoolPresetDialog",
    "AddDateDialog",
    "AddSchoolDirectoryDialog",
    "CreateTemplateDialog",
]
