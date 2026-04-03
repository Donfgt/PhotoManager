from __future__ import annotations

from datetime import date
from pathlib import Path

from PyQt5 import QtCore, QtGui, QtWidgets

try:
    from .photo_manager_models import SchoolPreset, WEEKDAY_LABELS, format_month_day
    from .ui_interactions import attach_hover_shadow, set_pointing_cursor
except ImportError:
    from photo_manager_models import SchoolPreset, WEEKDAY_LABELS, format_month_day
    from ui_interactions import attach_hover_shadow, set_pointing_cursor


class WeekdaySelector(QtWidgets.QWidget):
    def __init__(self, parent: QtWidgets.QWidget | None = None):
        super().__init__(parent)
        layout = QtWidgets.QGridLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setHorizontalSpacing(10)
        layout.setVerticalSpacing(10)
        self.buttons: list[QtWidgets.QPushButton] = []

        for index, label in enumerate(WEEKDAY_LABELS):
            button = QtWidgets.QPushButton(label, self)
            button.setObjectName("chipButton")
            button.setCheckable(True)
            button.setMinimumHeight(34)
            row = index // 4
            column = index % 4
            layout.addWidget(button, row, column)
            self.buttons.append(button)
        set_pointing_cursor(self.buttons)

    def selected_weekdays(self) -> list[int]:
        return [index for index, button in enumerate(self.buttons) if button.isChecked()]

    def set_selected_weekdays(self, weekdays: list[int]) -> None:
        values = set(weekdays)
        for index, button in enumerate(self.buttons):
            button.setChecked(index in values)


class SchoolPresetCard(QtWidgets.QFrame):
    edit_requested = QtCore.pyqtSignal(str)

    def __init__(self, preset: SchoolPreset, parent: QtWidgets.QWidget | None = None):
        super().__init__(parent)
        self.preset = preset
        self.setObjectName("listItemCard")
        self.setFrameShape(QtWidgets.QFrame.StyledPanel)

        layout = QtWidgets.QHBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(12)

        text_layout = QtWidgets.QVBoxLayout()
        text_layout.setSpacing(4)

        title = QtWidgets.QLabel(preset.display_name, self)
        title.setObjectName("cardTitle")
        subtitle = QtWidgets.QLabel(f"上课时间：{preset.weekday_text}", self)
        subtitle.setObjectName("cardSubtitle")
        subtitle.setWordWrap(True)

        text_layout.addWidget(title)
        text_layout.addWidget(subtitle)
        layout.addLayout(text_layout, 1)

        self.edit_button = QtWidgets.QPushButton("编辑", self)
        self.edit_button.setObjectName("secondaryButton")
        self.edit_button.setFixedHeight(34)
        self.edit_button.clicked.connect(lambda: self.edit_requested.emit(self.preset.preset_id))
        layout.addWidget(self.edit_button, 0, QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)

        set_pointing_cursor(self.edit_button)
        attach_hover_shadow(self, effect_target=self, blur_start=16, blur_end=22)

    def mouseDoubleClickEvent(self, event) -> None:
        self.edit_requested.emit(self.preset.preset_id)
        super().mouseDoubleClickEvent(event)


class DateListItemWidget(QtWidgets.QFrame):
    remove_requested = QtCore.pyqtSignal(str)

    def __init__(self, target_date: date, parent: QtWidgets.QWidget | None = None):
        super().__init__(parent)
        self.target_date = target_date
        self.date_text = format_month_day(target_date)
        self.setObjectName("dateItemCard")
        self.setMouseTracking(True)

        layout = QtWidgets.QHBoxLayout(self)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(8)

        title = QtWidgets.QLabel(self.date_text, self)
        title.setObjectName("cardTitle")
        subtitle = QtWidgets.QLabel(target_date.strftime("%Y-%m-%d"), self)
        subtitle.setObjectName("cardSubtitle")

        text_layout = QtWidgets.QVBoxLayout()
        text_layout.setSpacing(2)
        text_layout.addWidget(title)
        text_layout.addWidget(subtitle)
        layout.addLayout(text_layout, 1)

        self.remove_button = QtWidgets.QPushButton("删除", self)
        self.remove_button.setObjectName("dangerButton")
        self.remove_button.setFixedHeight(30)
        self.remove_button.setVisible(False)
        self.remove_button.clicked.connect(lambda: self.remove_requested.emit(self.date_text))
        layout.addWidget(self.remove_button, 0, QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)

        set_pointing_cursor(self.remove_button)

    def enterEvent(self, event) -> None:
        self.remove_button.setVisible(True)
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:
        self.remove_button.setVisible(False)
        super().leaveEvent(event)


class HoverTreeWidget(QtWidgets.QTreeWidget):
    hovered_item_changed = QtCore.pyqtSignal(object)

    def __init__(self, parent: QtWidgets.QWidget | None = None):
        super().__init__(parent)
        self._hovered_item: QtWidgets.QTreeWidgetItem | None = None
        self._hover_brush = QtGui.QBrush(QtGui.QColor(120, 114, 203, 28))
        self.setMouseTracking(True)
        self.viewport().setMouseTracking(True)

    def mouseMoveEvent(self, event: QtGui.QMouseEvent) -> None:
        self.sync_hover_from_pos(event.pos())
        super().mouseMoveEvent(event)

    def leaveEvent(self, event: QtCore.QEvent) -> None:
        self._set_hovered_item(None)
        super().leaveEvent(event)

    def clear(self) -> None:
        self._hovered_item = None
        super().clear()

    def set_hovered_item(self, item: QtWidgets.QTreeWidgetItem | None) -> None:
        self._set_hovered_item(item)

    def sync_hover_from_pos(self, pos: QtCore.QPoint) -> None:
        self._set_hovered_item(self._item_for_hover_pos(pos))

    def _item_for_hover_pos(self, pos: QtCore.QPoint) -> QtWidgets.QTreeWidgetItem | None:
        probe_x = max(1, self.header().sectionViewportPosition(0) + 1)
        return self.itemAt(probe_x, pos.y())

    def _set_hovered_item(self, item: QtWidgets.QTreeWidgetItem | None) -> None:
        if self._hovered_item is item:
            return
        self._apply_hover_style(self._hovered_item, hovered=False)
        self._hovered_item = item
        self._apply_hover_style(self._hovered_item, hovered=True)
        self.hovered_item_changed.emit(item)


    def _apply_hover_style(self, item: QtWidgets.QTreeWidgetItem | None, hovered: bool) -> None:
        if item is None:
            return
        brush = self._hover_brush if hovered else None
        for column in range(self.columnCount()):
            item.setData(column, QtCore.Qt.BackgroundRole, brush)


class BaseTreeActionWidget(QtWidgets.QWidget):
    hover_state_changed = QtCore.pyqtSignal(bool)

    def __init__(self, parent: QtWidgets.QWidget | None = None):
        super().__init__(parent)
        self.setAttribute(QtCore.Qt.WA_StyledBackground, False)
        self.setAutoFillBackground(False)
        self.setSizePolicy(QtWidgets.QSizePolicy.MinimumExpanding, QtWidgets.QSizePolicy.Fixed)
        self.setMinimumHeight(34)
        self.setMouseTracking(True)
        self._buttons: list[QtWidgets.QPushButton] = []

    def register_buttons(self, *buttons: QtWidgets.QPushButton) -> None:
        self._buttons.extend(buttons)
        for button in buttons:
            policy = button.sizePolicy()
            policy.setRetainSizeWhenHidden(True)
            button.setSizePolicy(policy)
            button.setMouseTracking(True)
        if buttons:
            set_pointing_cursor(*buttons)
        self.set_actions_visible(False)

    def enterEvent(self, a0: QtCore.QEvent) -> None:
        self.hover_state_changed.emit(True)
        super().enterEvent(a0)

    def leaveEvent(self, a0: QtCore.QEvent) -> None:
        self.hover_state_changed.emit(False)
        super().leaveEvent(a0)

    def mouseMoveEvent(self, a0: QtGui.QMouseEvent) -> None:
        self.hover_state_changed.emit(True)
        super().mouseMoveEvent(a0)

    def set_actions_visible(self, visible: bool) -> None:
        for button in self._buttons:
            button.setVisible(visible)
            button.setEnabled(visible)



class DirectoryActionWidget(BaseTreeActionWidget):
    pack_requested = QtCore.pyqtSignal(str)
    edit_requested = QtCore.pyqtSignal(str)
    add_requested = QtCore.pyqtSignal(str)
    delete_requested = QtCore.pyqtSignal(str)

    def __init__(
        self,
        directory: Path,
        *,
        allow_pack: bool = False,
        allow_edit: bool = False,
        allow_add: bool = False,
        parent: QtWidgets.QWidget | None = None,
    ):
        super().__init__(parent)
        self.directory = Path(directory)
        layout = QtWidgets.QHBoxLayout(self)
        layout.setContentsMargins(0, 4, 0, 4)
        layout.setSpacing(6)
        layout.setAlignment(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
        layout.addStretch(1)

        buttons: list[QtWidgets.QPushButton] = []
        if allow_pack:
            self.pack_button = QtWidgets.QPushButton("打包", self)
            self.pack_button.setObjectName("packButton")
            self.pack_button.setFixedSize(56, 26)
            self.pack_button.clicked.connect(lambda: self.pack_requested.emit(str(self.directory)))
            layout.addWidget(self.pack_button, 0, QtCore.Qt.AlignVCenter)
            buttons.append(self.pack_button)
        else:
            self.pack_button = None

        if allow_edit:
            self.edit_button = QtWidgets.QPushButton("编辑", self)
            self.edit_button.setObjectName("itemActionButton")
            self.edit_button.setFixedSize(52, 26)
            self.edit_button.clicked.connect(lambda: self.edit_requested.emit(str(self.directory)))
            layout.addWidget(self.edit_button, 0, QtCore.Qt.AlignVCenter)
            buttons.append(self.edit_button)
        else:
            self.edit_button = None

        if allow_add:
            self.add_button = QtWidgets.QPushButton("添加", self)
            self.add_button.setObjectName("itemActionButton")
            self.add_button.setFixedSize(52, 26)
            self.add_button.clicked.connect(lambda: self.add_requested.emit(str(self.directory)))
            layout.addWidget(self.add_button, 0, QtCore.Qt.AlignVCenter)
            buttons.append(self.add_button)
        else:
            self.add_button = None

        self.delete_button = QtWidgets.QPushButton("删除", self)
        self.delete_button.setObjectName("dangerMiniButton")
        self.delete_button.setFixedSize(56, 26)
        self.delete_button.clicked.connect(lambda: self.delete_requested.emit(str(self.directory)))
        layout.addWidget(self.delete_button, 0, QtCore.Qt.AlignVCenter)
        buttons.append(self.delete_button)

        self.register_buttons(*buttons)


class DateFolderActionWidget(BaseTreeActionWidget):
    auto_name_requested = QtCore.pyqtSignal(str)
    upload_requested = QtCore.pyqtSignal(str)
    clear_requested = QtCore.pyqtSignal(str)
    delete_requested = QtCore.pyqtSignal(str)
    copy_path_requested = QtCore.pyqtSignal(str)   # 新增信号

    def __init__(self, directory: Path, parent: QtWidgets.QWidget | None = None):
        super().__init__(parent)
        self.directory = Path(directory)
        layout = QtWidgets.QHBoxLayout(self)
        layout.setContentsMargins(0, 4, 0, 4)
        layout.setSpacing(5)
        layout.setAlignment(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
        layout.addStretch(1)

        self.auto_name_button = QtWidgets.QPushButton("自动命名", self)
        self.auto_name_button.setObjectName("itemActionButton")
        self.auto_name_button.setFixedSize(72, 26)
        self.upload_button = QtWidgets.QPushButton("上传", self)
        self.upload_button.setObjectName("itemActionButton")
        self.upload_button.setFixedSize(56, 26)
        self.clear_button = QtWidgets.QPushButton("清空", self)
        self.clear_button.setObjectName("itemActionButton")
        self.clear_button.setFixedSize(56, 26)
        self.copy_path_button = QtWidgets.QPushButton("复制路径", self)   # 新增
        self.copy_path_button.setObjectName("itemActionButton")
        self.copy_path_button.setFixedSize(72, 26)                       # 宽度与自动命名相同
        self.delete_button = QtWidgets.QPushButton("删除", self)
        self.delete_button.setObjectName("dangerMiniButton")
        self.delete_button.setFixedSize(56, 26)

        layout.addWidget(self.auto_name_button)
        layout.addWidget(self.upload_button)
        layout.addWidget(self.clear_button)
        layout.addWidget(self.copy_path_button)   # 新增
        layout.addWidget(self.delete_button)

        # 连接信号
        self.auto_name_button.clicked.connect(lambda: self.auto_name_requested.emit(str(self.directory)))
        self.upload_button.clicked.connect(lambda: self.upload_requested.emit(str(self.directory)))
        self.clear_button.clicked.connect(lambda: self.clear_requested.emit(str(self.directory)))
        self.copy_path_button.clicked.connect(lambda: self.copy_path_requested.emit(str(self.directory)))   # 新增
        self.delete_button.clicked.connect(lambda: self.delete_requested.emit(str(self.directory)))

        # 注册所有按钮（用于显示/隐藏）
        self.register_buttons(
            self.auto_name_button, self.upload_button, self.clear_button,
            self.copy_path_button, self.delete_button   # 新增
        )


__all__ = [
    "WeekdaySelector",
    "SchoolPresetCard",
    "DateListItemWidget",
    "HoverTreeWidget",
    "BaseTreeActionWidget",
    "DirectoryActionWidget",
    "DateFolderActionWidget",
]
