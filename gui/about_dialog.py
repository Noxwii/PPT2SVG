import sys
from pathlib import Path

from PySide6.QtCore import QFile
from PySide6.QtUiTools import QUiLoader
from PySide6.QtWidgets import QPushButton
import gui.resources_rc  # 注册 Qt 资源（:/logo.png），供窗口图标与 logo 像素图使用


class AboutDialog:
    """关于对话框：展示软件作者信息（about.ui）。

    经 QUiLoader 加载 about.ui；aboutOkButton 关闭对话框。
    """

    def __init__(self, parent=None) -> None:

        self.dialog = None
        self.parent = parent
        self.about_ok_button = None

        self.load_ui()
        self.load_widgets()
        self.connect_signals()

    @staticmethod
    def _ui_path(filename: str) -> Path:
        # 运行时资源相对本模块目录；PyInstaller 打包后会解压到
        # _MEIPASS，这里统一两种定位，避免打包阶段再回头改路径。
        base = getattr(sys, "_MEIPASS", None)
        if base:
            return Path(base) / "gui" / "ui" / filename
        return Path(__file__).resolve().parent / "ui" / filename

    def load_ui(self) -> None:

        ui_path = self._ui_path("about.ui")

        if not ui_path.exists():
            raise FileNotFoundError(f"UI file not found: {ui_path}")

        loader = QUiLoader()
        ui_file = QFile(str(ui_path))

        if not ui_file.open(QFile.ReadOnly):
            raise IOError(f"Cannot open UI file: {ui_path}")

        self.dialog = loader.load(ui_file, self.parent)
        ui_file.close()

        if self.dialog is None:
            raise RuntimeError(
                "Failed to load UI — check about.ui widget definitions"
            )

    def load_widgets(self) -> None:

        self.about_ok_button = self.dialog.findChild(
            QPushButton, "aboutOkButton"
        )

    def connect_signals(self) -> None:

        self.about_ok_button.clicked.connect(self.dialog.accept)

    def show(self) -> None:

        self.dialog.show()

    def exec(self) -> int:

        return self.dialog.exec()
