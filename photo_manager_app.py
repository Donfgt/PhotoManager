from __future__ import annotations

import sys
from pathlib import Path


from PyQt5 import QtCore, QtGui, QtWidgets


if __package__ in {None, ""}:
    project_root = Path(__file__).resolve().parent.parent
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))
    from Project.photo_manager_dialogs import AddDateDialog, AddSchoolDirectoryDialog, CreateTemplateDialog, SchoolPresetDialog

    from Project.photo_manager_services import PACKAGES_DIR, SCHOOLS_DIR, TEMPLATES_DIR, SchoolPresetRepository, TemplateService, ensure_app_directories
    from Project.photo_manager_theme import app_stylesheet
    from Project.photo_manager_widgets import BaseTreeActionWidget, DateFolderActionWidget, DirectoryActionWidget, HoverTreeWidget, SchoolPresetCard

    from Project.ui_interactions import apply_frameless, set_pointing_cursor
else:
    from .photo_manager_dialogs import AddDateDialog, AddSchoolDirectoryDialog, CreateTemplateDialog, SchoolPresetDialog

    from .photo_manager_services import PACKAGES_DIR, SCHOOLS_DIR, TEMPLATES_DIR, SchoolPresetRepository, TemplateService, ensure_app_directories
    from .photo_manager_theme import app_stylesheet
    from .photo_manager_widgets import BaseTreeActionWidget, DateFolderActionWidget, DirectoryActionWidget, HoverTreeWidget, SchoolPresetCard
    from .ui_interactions import apply_frameless, set_pointing_cursor





class PhotoDirectoryManagerWindow(QtWidgets.QMainWindow):
    tree_empty_hint: QtWidgets.QLabel
    directory_tree: HoverTreeWidget
    school_empty_hint: QtWidgets.QLabel
    school_list: QtWidgets.QListWidget


    def __init__(self):

        super().__init__()
        self.tree_empty_hint = QtWidgets.QLabel()
        self.directory_tree = HoverTreeWidget()
        self.school_empty_hint = QtWidgets.QLabel()
        self.school_list = QtWidgets.QListWidget()
        ensure_app_directories()




        self.repository = SchoolPresetRepository(SCHOOLS_DIR)
        self.template_service = TemplateService(TEMPLATES_DIR)
        self.presets = []
        self.owner_name_cache = ""
        self._tree_action_widgets: list[tuple[QtWidgets.QTreeWidgetItem, BaseTreeActionWidget]] = []

        self._file_icon = self.style().standardIcon(QtWidgets.QStyle.SP_FileIcon)


        self.setObjectName("appWindow")
        self.setWindowTitle("照片整理工具")
        self.resize(1320, 820)
        self.setMinimumSize(1120, 720)

        self._build_ui()
        self._connect_events()
        self._refresh_all()
        apply_frameless(self, drag_height=90, translucent=True)

    def _build_ui(self) -> None:
        central_widget = QtWidgets.QWidget(self)
        self.setCentralWidget(central_widget)

        root_layout = QtWidgets.QVBoxLayout(central_widget)
        root_layout.setContentsMargins(18, 18, 18, 18)
        root_layout.setSpacing(0)

        self.window_card = QtWidgets.QFrame(central_widget)
        self.window_card.setObjectName("windowCard")
        root_layout.addWidget(self.window_card)
        self._apply_shadow(self.window_card)

        shell_layout = QtWidgets.QVBoxLayout(self.window_card)
        shell_layout.setContentsMargins(0, 0, 0, 0)
        shell_layout.setSpacing(0)

        self.titlebar = QtWidgets.QFrame(self.window_card)
        self.titlebar.setObjectName("titlebar")
        self.titlebar.setFixedHeight(78)
        shell_layout.addWidget(self.titlebar)

        titlebar_layout = QtWidgets.QHBoxLayout(self.titlebar)
        titlebar_layout.setContentsMargins(24, 14, 18, 14)

        titlebar_layout.setSpacing(16)

        title_layout = QtWidgets.QVBoxLayout()
        title_layout.setSpacing(2)

        self.window_title = QtWidgets.QLabel("上课图片整理&打包", self.titlebar)
        self.window_title.setObjectName("windowTitle")
        self.window_subtitle = QtWidgets.QLabel("作者HeZ，内部使用，免费开源，禁止商用", self.titlebar)
        self.window_subtitle.setObjectName("windowSubtitle")
        title_layout.addWidget(self.window_title)
        title_layout.addWidget(self.window_subtitle)
        titlebar_layout.addLayout(title_layout, 1)

        self.summary_label = QtWidgets.QLabel("准备就绪", self.titlebar)
        self.summary_label.setObjectName("summaryLabel")
        self.summary_label.setAlignment(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
        titlebar_layout.addWidget(self.summary_label, 0, QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)

        self.min_button = QtWidgets.QPushButton("—", self.titlebar)
        self.min_button.setObjectName("titleIconButton")
        self.close_button = QtWidgets.QPushButton("×", self.titlebar)
        self.close_button.setObjectName("titleIconButton")
        titlebar_layout.addWidget(self.min_button)
        titlebar_layout.addWidget(self.close_button)

        self.toolbar_frame = QtWidgets.QFrame(self.window_card)
        self.toolbar_frame.setObjectName("toolbarFrame")
        shell_layout.addWidget(self.toolbar_frame)

        toolbar_layout = QtWidgets.QHBoxLayout(self.toolbar_frame)
        toolbar_layout.setContentsMargins(24, 16, 24, 16)
        toolbar_layout.setSpacing(12)

        self.create_directory_button = QtWidgets.QPushButton("创建目录", self.toolbar_frame)
        self.create_directory_button.setObjectName("toolbarPrimaryButton")
        self.school_preset_button = QtWidgets.QPushButton("预设学校", self.toolbar_frame)
        self.school_preset_button.setObjectName("toolbarPrimaryButton")
        self.open_templates_button = QtWidgets.QPushButton("打开目录列表", self.toolbar_frame)
        self.open_templates_button.setObjectName("secondaryButton")
        toolbar_layout.addWidget(self.create_directory_button)
        toolbar_layout.addWidget(self.school_preset_button)
        toolbar_layout.addWidget(self.open_templates_button)
        self.open_packages_button = QtWidgets.QPushButton("打开包列表", self.toolbar_frame)
        self.open_packages_button.setObjectName("secondaryButton")
        toolbar_layout.addWidget(self.open_packages_button)
        toolbar_layout.addStretch(1)


        self.template_count_label = QtWidgets.QLabel("目录包 0", self.toolbar_frame)
        self.template_count_label.setObjectName("countBadge")
        self.school_count_label = QtWidgets.QLabel("学校 0", self.toolbar_frame)
        self.school_count_label.setObjectName("countBadge")
        toolbar_layout.addWidget(self.template_count_label)
        toolbar_layout.addWidget(self.school_count_label)

        body_widget = QtWidgets.QWidget(self.window_card)
        shell_layout.addWidget(body_widget, 1)
        body_layout = QtWidgets.QVBoxLayout(body_widget)
        body_layout.setContentsMargins(18, 18, 18, 18)
        body_layout.setSpacing(0)

        self.splitter = QtWidgets.QSplitter(QtCore.Qt.Horizontal, body_widget)
        self.splitter.setChildrenCollapsible(False)
        body_layout.addWidget(self.splitter)

        self.left_panel = self._build_left_panel()
        self.right_panel = self._build_right_panel()
        self.splitter.addWidget(self.left_panel)
        self.splitter.addWidget(self.right_panel)
        self.splitter.setStretchFactor(0, 7)
        self.splitter.setStretchFactor(1, 5)
        self.splitter.setSizes([760, 460])

        set_pointing_cursor(
            self.min_button,
            self.close_button,
            self.create_directory_button,
            self.school_preset_button,
            self.open_templates_button,
            self.open_packages_button,
        )


    def _build_left_panel(self) -> QtWidgets.QFrame:
        panel = QtWidgets.QFrame(self.splitter)
        panel.setObjectName("panelFrame")
        layout = QtWidgets.QVBoxLayout(panel)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)

        title_row = QtWidgets.QHBoxLayout()
        title_row.setSpacing(8)
        title_label = QtWidgets.QLabel("目录列表", panel)
        title_label.setObjectName("panelTitle")
        refresh_button = QtWidgets.QPushButton("刷新", panel)
        refresh_button.setObjectName("secondaryButton")
        refresh_button.setFixedHeight(40)
        refresh_button.setFixedWidth(70)
        refresh_button.clicked.connect(self._refresh_all)
        set_pointing_cursor(refresh_button)
        title_row.addWidget(title_label)
        title_row.addWidget(refresh_button)
        title_row.addStretch(1)

        hint = QtWidgets.QLabel(f"模板根目录：{TEMPLATES_DIR}", panel)
        hint.setObjectName("panelHint")
        hint.setWordWrap(True)

        layout.addLayout(title_row)
        layout.addWidget(hint)

        self.tree_empty_hint = QtWidgets.QLabel("还没有任何目录包，点击上方“创建目录”开始。", panel)
        self.tree_empty_hint.setObjectName("emptyHint")
        layout.addWidget(self.tree_empty_hint)

        self.directory_tree = HoverTreeWidget(panel)
        self.directory_tree.setHeaderLabels(["目录", "照片", "操作"])
        self.directory_tree.setRootIsDecorated(True)
        self.directory_tree.setAlternatingRowColors(False)
        self.directory_tree.setUniformRowHeights(False)
        self.directory_tree.setIndentation(22)
        self.directory_tree.setColumnWidth(0, 280)
        self.directory_tree.setColumnWidth(1, 60)
        self.directory_tree.setColumnWidth(2, 360)
        self.directory_tree.setIconSize(QtCore.QSize(34, 34))
        self.directory_tree.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.directory_tree.setMouseTracking(True)
        self.directory_tree.setSelectionMode(QtWidgets.QAbstractItemView.SingleSelection)

        layout.addWidget(self.directory_tree, 1)
        return panel

    def _build_right_panel(self) -> QtWidgets.QFrame:
        panel = QtWidgets.QFrame(self.splitter)
        panel.setObjectName("panelFrame")
        layout = QtWidgets.QVBoxLayout(panel)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)

        title = QtWidgets.QLabel("学校列表", panel)
        title.setObjectName("panelTitle")
        hint = QtWidgets.QLabel(f"学校预设将以 JSON 形式存放于：{SCHOOLS_DIR}", panel)
        hint.setObjectName("panelHint")
        hint.setWordWrap(True)
        layout.addWidget(title)
        layout.addWidget(hint)

        self.school_empty_hint = QtWidgets.QLabel("还没有学校预设，点击上方“预设学校”新增。", panel)
        self.school_empty_hint.setObjectName("emptyHint")
        layout.addWidget(self.school_empty_hint)

        self.school_list = QtWidgets.QListWidget(panel)
        self.school_list.setSpacing(8)
        self.school_list.setSelectionMode(QtWidgets.QAbstractItemView.NoSelection)
        self.school_list.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        self.school_list.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        layout.addWidget(self.school_list, 1)
        return panel

    def _connect_events(self) -> None:
        self.min_button.clicked.connect(self.showMinimized)
        self.close_button.clicked.connect(self.close)
        self.school_preset_button.clicked.connect(self._create_school_preset)
        self.create_directory_button.clicked.connect(self._create_template_bundle)
        self.open_templates_button.clicked.connect(self._open_templates_directory)
        self.open_packages_button.clicked.connect(self._open_packages_directory)
        self.directory_tree.hovered_item_changed.connect(self._update_tree_action_visibility)

    def _refresh_all(self) -> None:
        self._refresh_presets()
        self._refresh_tree()
        self._update_summary_label()

    def _refresh_presets(self) -> None:
        self.presets = self.repository.list_presets()
        self.school_list.clear()

        for preset in self.presets:
            item = QtWidgets.QListWidgetItem()
            item.setSizeHint(QtCore.QSize(0, 78))
            self.school_list.addItem(item)
            widget = SchoolPresetCard(preset, self.school_list)
            widget.edit_requested.connect(self._edit_school_preset)
            self.school_list.setItemWidget(item, widget)

        self.school_count_label.setText(f"学校 {len(self.presets)}")
        self.school_empty_hint.setVisible(not self.presets)
        self._update_summary_label()

    def _refresh_tree(self) -> None:
        self.directory_tree.clear()
        self._tree_action_widgets.clear()
        folder_icon = self.style().standardIcon(QtWidgets.QStyle.SP_DirIcon)

        bundles = self.template_service.scan_bundles()
        for bundle in bundles:
            bundle_item = QtWidgets.QTreeWidgetItem([bundle.label, "", ""])
            bundle_item.setIcon(0, folder_icon)
            self.directory_tree.addTopLevelItem(bundle_item)
            self._bind_directory_actions(bundle_item, bundle.path, allow_pack=True, allow_edit=True)

            for owner in bundle.owners:
                for school in owner.schools:
                    school_item = QtWidgets.QTreeWidgetItem([school.label, "", ""])
                    school_item.setIcon(0, folder_icon)
                    bundle_item.addChild(school_item)
                    self._bind_directory_actions(school_item, school.path, allow_add=True)

                    for date_node in school.dates:
                        date_item = QtWidgets.QTreeWidgetItem([date_node.label, f"{date_node.file_count} 张", ""])
                        date_item.setIcon(0, folder_icon)
                        school_item.addChild(date_item)
                        action_widget = DateFolderActionWidget(date_node.path, self.directory_tree)
                        action_widget.auto_name_requested.connect(self._auto_name_photos)
                        action_widget.upload_requested.connect(self._upload_photos)
                        action_widget.clear_requested.connect(self._clear_directory)
                        action_widget.copy_path_requested.connect(self._copy_directory_path)
                        action_widget.delete_requested.connect(self._delete_directory)
                        self._register_action_widget(date_item, action_widget)

                        for photo_node in date_node.photos:
                            photo_item = QtWidgets.QTreeWidgetItem([photo_node.label, "", ""])
                            photo_item.setIcon(0, self._create_photo_icon(photo_node.path))
                            photo_item.setToolTip(0, str(photo_node.path))
                            date_item.addChild(photo_item)


        self.directory_tree.expandToDepth(1)
        self._update_tree_action_visibility(None)
        self.template_count_label.setText(f"目录包 {len(bundles)}")
        self.tree_empty_hint.setVisible(not bundles)
        self._update_summary_label()

    def _bind_directory_actions(
        self,
        item: QtWidgets.QTreeWidgetItem,
        directory: Path,
        allow_pack: bool = False,
        allow_edit: bool = False,
        allow_add: bool = False,
    ) -> None:
        action_widget = DirectoryActionWidget(
            directory,
            allow_pack=allow_pack,
            allow_edit=allow_edit,
            allow_add=allow_add,
            parent=self.directory_tree,
        )
        action_widget.delete_requested.connect(self._delete_directory)
        if allow_pack:
            action_widget.pack_requested.connect(self._pack_directory)
        if allow_edit:
            action_widget.edit_requested.connect(self._add_school_directory)
        if allow_add:
            action_widget.add_requested.connect(self._add_date_directory)
        self._register_action_widget(item, action_widget)


    def _register_action_widget(self, item: QtWidgets.QTreeWidgetItem, widget: BaseTreeActionWidget) -> None:
        widget.set_actions_visible(False)
        widget.hover_state_changed.connect(
            lambda hovered, current_item=item: self._handle_action_widget_hover(current_item, hovered)
        )
        self.directory_tree.setItemWidget(item, 2, widget)
        row_height = max(34, widget.sizeHint().height())
        row_size = QtCore.QSize(0, row_height)
        for column in range(self.directory_tree.columnCount()):
            item.setSizeHint(column, row_size)
        self._tree_action_widgets.append((item, widget))

    def _handle_action_widget_hover(self, item: QtWidgets.QTreeWidgetItem, hovered: bool) -> None:
        if hovered:
            self.directory_tree.set_hovered_item(item)
            return
        QtCore.QTimer.singleShot(0, self._sync_tree_hover_from_cursor)

    def _sync_tree_hover_from_cursor(self) -> None:
        cursor_pos = self.directory_tree.viewport().mapFromGlobal(QtGui.QCursor.pos())
        if self.directory_tree.viewport().rect().contains(cursor_pos):
            self.directory_tree.sync_hover_from_pos(cursor_pos)
            return
        self.directory_tree.set_hovered_item(None)

    def _update_tree_action_visibility(self, hovered_item: QtWidgets.QTreeWidgetItem | None) -> None:
        for item, widget in self._tree_action_widgets:
            widget.set_actions_visible(item is hovered_item)


    def _create_photo_icon(self, photo_path: Path) -> QtGui.QIcon:
        pixmap = QtGui.QPixmap(str(photo_path))
        if pixmap.isNull():
            return self._file_icon
        preview = pixmap.scaled(34, 34, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation)
        return QtGui.QIcon(preview)

    def _update_summary_label(self) -> None:
        greeting = self._get_greeting()
        self.summary_label.setText(greeting + ", 打工人!")

    def _get_greeting(self) -> str:
        from datetime import datetime
        hour = datetime.now().hour
        if 20 <= hour <= 23:
            return "晚上好"
        elif 0 <= hour < 5:
            return "凌晨好"
        elif 5 <= hour < 11:
            return "早上好"
        elif 11 <= hour < 13:
            return "中午好"
        elif 13 <= hour < 20:
            return "下午好"
        else:
            return "你好"   # 防御性回退

    def _open_templates_directory(self) -> None:
        opened = QtGui.QDesktopServices.openUrl(QtCore.QUrl.fromLocalFile(str(TEMPLATES_DIR)))
        if not opened:
            QtWidgets.QMessageBox.warning(self, "提示", f"无法打开目录：\n{TEMPLATES_DIR}")

    def _open_packages_directory(self) -> None:
        opened = QtGui.QDesktopServices.openUrl(QtCore.QUrl.fromLocalFile(str(PACKAGES_DIR)))
        if not opened:
            QtWidgets.QMessageBox.warning(self, "提示", f"无法打开目录：\n{PACKAGES_DIR}")

    def _create_school_preset(self) -> None:


        dialog = SchoolPresetDialog(parent=self)
        result = dialog.exec_()
        if result == QtWidgets.QDialog.Accepted:
            preset = dialog.build_preset()
            self.repository.save(preset)
            self._refresh_presets()
            QtWidgets.QMessageBox.information(self, "完成", f"已新增学校预设：{preset.display_name}")

    def _edit_school_preset(self, preset_id: str) -> None:
        preset = next((item for item in self.presets if item.preset_id == preset_id), None)
        if preset is None:
            return
        dialog = SchoolPresetDialog(preset=preset, parent=self)
        result = dialog.exec_()
        if result == SchoolPresetDialog.DELETE_RESULT:
            if self.repository.delete(preset_id):
                self._refresh_presets()
                QtWidgets.QMessageBox.information(self, "完成", "学校预设已删除。")
            return
        if result == QtWidgets.QDialog.Accepted:
            updated_preset = dialog.build_preset()
            self.repository.save(updated_preset)
            self._refresh_presets()
            QtWidgets.QMessageBox.information(self, "完成", f"已更新学校预设：{updated_preset.display_name}")

    def _create_template_bundle(self) -> None:
        if not self.presets:
            QtWidgets.QMessageBox.information(self, "提示", "请先创建至少一个学校预设。")
            return

        dialog = CreateTemplateDialog(self.presets, owner_name=self.owner_name_cache, parent=self)
        if dialog.exec_() != QtWidgets.QDialog.Accepted:
            return

        payload = dialog.result_payload()
        owner_name = payload["owner_name"]
        self.owner_name_cache = owner_name
        try:
            bundle_path = self.template_service.create_template_bundle(
                owner_name=owner_name,
                year=payload["year"],
                month=payload["month"],
                plans=payload["plans"],
            )

        except FileExistsError as error:
            QtWidgets.QMessageBox.warning(self, "目录已存在", str(error))
            return
        except ValueError as error:
            QtWidgets.QMessageBox.warning(self, "提示", str(error))
            return

        self._refresh_tree()
        QtWidgets.QMessageBox.information(
            self,
            "创建成功",
            f"目录结构已创建：\n{bundle_path}",
        )

    def _add_school_directory(self, directory: str) -> None:
        if not self.presets:
            QtWidgets.QMessageBox.information(self, "提示", "请先创建至少一个学校预设。")
            return

        dialog = AddSchoolDirectoryDialog(self.presets, self)
        if dialog.exec_() != QtWidgets.QDialog.Accepted or dialog.selected_preset is None:
            return

        bundle_dir = Path(directory)
        try:
            school_dir = self.template_service.add_school_directory(bundle_dir, dialog.selected_preset)
        except (FileExistsError, FileNotFoundError, ValueError) as error:
            QtWidgets.QMessageBox.warning(self, "提示", str(error))
            return

        self._refresh_tree()
        QtWidgets.QMessageBox.information(self, "完成", f"已新增学校目录：\n{school_dir}")

    def _add_date_directory(self, directory: str) -> None:
        school_dir = Path(directory)
        try:
            year, month = self.template_service.bundle_period(school_dir)
        except ValueError as error:
            QtWidgets.QMessageBox.warning(self, "提示", str(error))
            return

        dialog = AddDateDialog(year, month, self)
        if dialog.exec_() != QtWidgets.QDialog.Accepted or dialog.selected_date is None:
            return

        try:
            date_dir = self.template_service.add_date_directory(school_dir, dialog.selected_date)
        except (FileExistsError, FileNotFoundError, ValueError) as error:
            QtWidgets.QMessageBox.warning(self, "提示", str(error))
            return

        self._refresh_tree()
        QtWidgets.QMessageBox.information(self, "完成", f"已新增日期目录：\n{date_dir}")

    def _auto_name_photos(self, directory: str) -> None:
        date_dir = Path(directory)
        answer = QtWidgets.QMessageBox.question(
            self,
            "确认自动命名",
            f"确认将 {date_dir.name} 目录下的所有照片按“日期+编号”自动重命名吗？",
        )
        if answer != QtWidgets.QMessageBox.Yes:
            return

        try:
            renamed_files = self.template_service.auto_rename_images(date_dir)
        except FileNotFoundError as error:
            QtWidgets.QMessageBox.warning(self, "提示", str(error))
            return

        if not renamed_files:
            QtWidgets.QMessageBox.information(self, "提示", "该日期目录下没有可重命名的图片。")
            return

        self._refresh_tree()
        QtWidgets.QMessageBox.information(self, "完成", f"已自动命名 {len(renamed_files)} 张照片。")

    def _upload_photos(self, directory: str) -> None:

        files, _ = QtWidgets.QFileDialog.getOpenFileNames(
            self,
            "选择照片",
            str(Path.home()),
            "图片文件 (*.jpg *.jpeg *.png *.bmp *.webp *.gif)",
        )
        if not files:
            return
        saved_files = self.template_service.upload_images(Path(directory), files)
        if not saved_files:
            QtWidgets.QMessageBox.warning(self, "提示", "没有成功导入任何图片，请确认所选文件格式是否正确。")
            return
        self._refresh_tree()
        QtWidgets.QMessageBox.information(self, "完成", f"已导入 {len(saved_files)} 张照片。")


    def _pack_directory(self, directory: str) -> None:
        directory_path = Path(directory)
        try:
            zip_path = self.template_service.create_owner_package(directory_path)
        except (FileNotFoundError, ValueError) as error:
            QtWidgets.QMessageBox.warning(self, "提示", str(error))
            return
        QtWidgets.QMessageBox.information(self, "打包完成", f"已生成压缩包：\n{zip_path}\n\n输出目录：\n{PACKAGES_DIR}")


    def _delete_directory(self, directory: str) -> None:
        directory_path = Path(directory)
        answer = QtWidgets.QMessageBox.question(
            self,
            "确认删除",
            f"确认删除目录 {directory_path.name} 及其内部所有内容吗？此操作不可撤销。",
        )
        if answer != QtWidgets.QMessageBox.Yes:
            return
        try:
            self.template_service.delete_directory(directory_path)
        except (FileNotFoundError, ValueError) as error:
            QtWidgets.QMessageBox.warning(self, "提示", str(error))
            return
        self._refresh_tree()
        QtWidgets.QMessageBox.information(self, "完成", f"已删除目录：\n{directory_path}")

    def _copy_directory_path(self, directory: str) -> None:
        clipboard = QtWidgets.QApplication.clipboard()
        clipboard.setText(directory)
        pos = QtGui.QCursor.pos()
        # 将 None 替换为 self
        QtWidgets.QToolTip.showText(pos, f"已复制路径：{directory}", self, QtCore.QRect(), 2000)

    def _clear_directory(self, directory: str) -> None:
        directory_path = Path(directory)
        answer = QtWidgets.QMessageBox.question(
            self,
            "确认清空",
            f"确认清空目录 {directory_path.name} 下的所有内容吗？此操作不可撤销。",
        )
        if answer != QtWidgets.QMessageBox.Yes:
            return
        removed_count = self.template_service.clear_date_directory(directory_path)
        self._refresh_tree()
        QtWidgets.QMessageBox.information(self, "完成", f"已清空目录，共移除 {removed_count} 项。")


    @staticmethod
    def _apply_shadow(widget: QtWidgets.QWidget) -> None:

        effect = QtWidgets.QGraphicsDropShadowEffect(widget)
        effect.setBlurRadius(28)
        effect.setOffset(0, 12)
        effect.setColor(QtGui.QColor(0, 0, 0, 65))
        widget.setGraphicsEffect(effect)



def main() -> int:
    app = QtWidgets.QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(app_stylesheet())
    window = PhotoDirectoryManagerWindow()
    window.show()
    return app.exec_()


if __name__ == "__main__":
    sys.exit(main())
