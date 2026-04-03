from typing import Iterable, Optional, Union


from PyQt5 import QtCore, QtGui, QtWidgets


class FramelessDragHelper(QtCore.QObject):
    def __init__(self, window: QtWidgets.QWidget, drag_height: int = 100):
        super().__init__(window)
        self.window = window
        self.drag_height = drag_height
        self._drag_pos: Optional[QtCore.QPoint] = None
        self.window.installEventFilter(self)

    def eventFilter(self, watched, event):
        if watched is not self.window:
            return super().eventFilter(watched, event)

        if event.type() == QtCore.QEvent.MouseButtonPress:
            if event.button() == QtCore.Qt.LeftButton and event.pos().y() <= self.drag_height:
                self._drag_pos = event.globalPos()
            return False

        if event.type() == QtCore.QEvent.MouseMove and self._drag_pos is not None:
            if event.buttons() & QtCore.Qt.LeftButton:
                delta = event.globalPos() - self._drag_pos
                self.window.move(self.window.pos() + delta)
                self._drag_pos = event.globalPos()
                return True

        if event.type() == QtCore.QEvent.MouseButtonRelease:
            self._drag_pos = None
            return False

        return super().eventFilter(watched, event)


class HoverShadowHelper(QtCore.QObject):
    def __init__(
        self,
        hover_target: QtWidgets.QWidget,
        effect_target: Optional[QtWidgets.QWidget] = None,
        blur_start: int = 25,
        blur_end: int = 35,
        offset: QtCore.QPoint = QtCore.QPoint(5, 5),
        color: QtGui.QColor = QtGui.QColor(0, 0, 0, 160),
    ):
        super().__init__(hover_target)
        self.hover_target = hover_target
        self.effect_target = effect_target or hover_target
        self.blur_start = blur_start
        self.blur_end = blur_end

        self.effect = QtWidgets.QGraphicsDropShadowEffect(self.effect_target)
        self.effect.setBlurRadius(self.blur_start)
        self.effect.setColor(color)
        self.effect.setOffset(offset)
        self.effect_target.setGraphicsEffect(self.effect)

        self.animation = QtCore.QPropertyAnimation(self.effect, b"blurRadius", self)
        self.animation.setDuration(300)
        self.hover_target.installEventFilter(self)

    def eventFilter(self, watched, event):
        if watched is self.hover_target:
            if event.type() == QtCore.QEvent.Enter:
                self.animation.stop()
                self.animation.setStartValue(self.effect.blurRadius())
                self.animation.setEndValue(self.blur_end)
                self.animation.start()
            elif event.type() == QtCore.QEvent.Leave:
                self.animation.stop()
                self.animation.setStartValue(self.effect.blurRadius())
                self.animation.setEndValue(self.blur_start)
                self.animation.start()
        return super().eventFilter(watched, event)


class LightboxDialog(QtWidgets.QDialog):
    def __init__(self, image_path: str, parent: Optional[QtWidgets.QWidget] = None):
        super().__init__(parent)
        self.image_path = image_path
        self.pixmap = QtGui.QPixmap(image_path)

        self.setWindowFlags(QtCore.Qt.FramelessWindowHint | QtCore.Qt.Dialog)
        self.setAttribute(QtCore.Qt.WA_TranslucentBackground)
        self.setWindowModality(QtCore.Qt.ApplicationModal)
        self.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))

        self.background = QtWidgets.QLabel(self)
        self.background.setStyleSheet("background-color: rgba(0, 0, 0, 0.8);")

        self.close_button = QtWidgets.QPushButton("×", self)
        self.close_button.setFixedSize(40, 40)
        self.close_button.setStyleSheet(
            """
            QPushButton {
                color: white;
                font-size: 24px;
                border: none;
                background: transparent;
            }
            QPushButton:hover {
                color: #cccccc;
            }
            """.strip()
        )
        self.close_button.clicked.connect(self.accept)

        self.image_label = QtWidgets.QLabel(self)
        self.image_label.setAlignment(QtCore.Qt.AlignCenter)

        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.addWidget(self.close_button, 0, QtCore.Qt.AlignRight)
        layout.addWidget(self.image_label, 1, QtCore.Qt.AlignCenter)

        self.opacity_effect = QtWidgets.QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self.opacity_effect)
        self.animation = QtCore.QPropertyAnimation(self.opacity_effect, b"opacity", self)
        self.animation.setDuration(300)
        self.animation.setStartValue(0)
        self.animation.setEndValue(1)
        self.animation.setEasingCurve(QtCore.QEasingCurve.OutCubic)

        self.update_image()

    def update_image(self):
        if self.pixmap.isNull():
            self.image_label.setText("图片加载失败")
            return

        if self.parent() is not None:
            width = max(320, int(self.parent().width() * 0.6))
            height = max(240, int(self.parent().height() * 0.6))
        else:
            geometry = QtWidgets.QApplication.primaryScreen().availableGeometry()
            width = max(320, int(geometry.width() * 0.6))
            height = max(240, int(geometry.height() * 0.6))

        scaled = self.pixmap.scaled(width, height, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation)
        self.image_label.setPixmap(scaled)

    def showEvent(self, event):
        if self.parent() is not None:
            self.resize(self.parent().size())
        self.background.setGeometry(self.rect())
        self.update_image()
        self.animation.start()
        super().showEvent(event)

    def resizeEvent(self, event):
        self.background.setGeometry(self.rect())
        self.update_image()
        super().resizeEvent(event)

    def mousePressEvent(self, event):
        if not self.image_label.geometry().contains(event.pos()):
            self.accept()
            return
        super().mousePressEvent(event)


def apply_frameless(window: QtWidgets.QWidget, drag_height: int = 100, translucent: bool = True) -> FramelessDragHelper:
    window.setWindowFlag(QtCore.Qt.FramelessWindowHint, True)
    if translucent:
        window.setAttribute(QtCore.Qt.WA_TranslucentBackground, True)
    helper = FramelessDragHelper(window, drag_height=drag_height)
    window._frameless_drag_helper = helper
    return helper


def attach_hover_shadow(
    hover_target: QtWidgets.QWidget,
    effect_target: Optional[QtWidgets.QWidget] = None,
    blur_start: int = 25,
    blur_end: int = 35,
) -> HoverShadowHelper:
    helper = HoverShadowHelper(
        hover_target=hover_target,
        effect_target=effect_target,
        blur_start=blur_start,
        blur_end=blur_end,
    )
    hover_target._hover_shadow_helper = helper
    return helper


WidgetLike = Optional[Union[QtWidgets.QWidget, Iterable[QtWidgets.QWidget]]]


def set_pointing_cursor(*widgets: WidgetLike) -> None:
    for widget in widgets:
        if widget is None:
            continue
        if isinstance(widget, Iterable) and not isinstance(widget, QtWidgets.QWidget):
            for item in widget:
                if isinstance(item, QtWidgets.QWidget):
                    item.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
            continue
        if isinstance(widget, QtWidgets.QWidget):
            widget.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))



def open_lightbox(image_path: str, parent: Optional[QtWidgets.QWidget] = None) -> int:
    dialog = LightboxDialog(image_path, parent)
    return dialog.exec_()


__all__ = [
    "FramelessDragHelper",
    "HoverShadowHelper",
    "LightboxDialog",
    "apply_frameless",
    "attach_hover_shadow",
    "set_pointing_cursor",
    "open_lightbox",
]
