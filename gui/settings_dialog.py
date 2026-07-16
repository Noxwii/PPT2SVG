import sys
from pathlib import Path

from PySide6.QtCore import QFile
from PySide6.QtUiTools import QUiLoader
from PySide6.QtWidgets import (
    QLineEdit,
    QSpinBox,
    QCheckBox,
    QPushButton,
)

from config.settings import settings
from gui.about_dialog import AboutDialog
import gui.resources_rc  # 注册 Qt 资源（:/logo.png），供窗口图标使用


class SettingsDialog:
    """设置对话框：承接从主窗口迁出的设置读写与信号。"""

    def __init__(self, parent=None) -> None:

        self.dialog = None
        self.parent = parent

        self.output_folder_name_line = None
        self.svg_name_line = None
        self.crop_margin_spinbox = None
        self.open_output_folder_checkbox = None
        self.auto_crop_checkbox = None
        self.ok_button = None
        self.about_button = None

        self.load_ui()
        self.load_widgets()
        self.load_settings()
        self.connect_signals()

    # ==========================================================
    # UI
    # ==========================================================

    @staticmethod
    def _ui_path(filename: str) -> Path:
        # 运行时资源相对本模块目录；PyInstaller 单文件打包后会解压到
        # _MEIPASS，这里统一两种定位，避免打包阶段再回头改路径。
        base = getattr(sys, "_MEIPASS", None)
        if base:
            return Path(base) / "gui" / "ui" / filename
        return Path(__file__).resolve().parent / "ui" / filename

    def load_ui(self) -> None:

        ui_path = self._ui_path("settings_dialog.ui")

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
                "Failed to load UI — check settings_dialog.ui widget definitions"
            )

    def load_widgets(self) -> None:

        self.output_folder_name_line = self.dialog.findChild(
            QLineEdit, "outputFolderNameLine"
        )
        self.svg_name_line = self.dialog.findChild(
            QLineEdit, "svgNameLine"
        )
        self.crop_margin_spinbox = self.dialog.findChild(
            QSpinBox, "cropMarginSpinBox"
        )
        self.open_output_folder_checkbox = self.dialog.findChild(
            QCheckBox, "openOutputFolderCheckBox"
        )
        self.auto_crop_checkbox = self.dialog.findChild(
            QCheckBox, "autoCropCheckBox"
        )
        self.ok_button = self.dialog.findChild(
            QPushButton, "okButton"
        )
        self.about_button = self.dialog.findChild(
            QPushButton, "aboutButton"
        )

    # ==========================================================
    # Settings
    # ==========================================================

    def load_settings(self) -> None:

        self.output_folder_name_line.setText(
            settings.get("output_folder_name", "")
        )
        self.svg_name_line.setText(
            settings.get("svg_name", "")
        )
        self.crop_margin_spinbox.setValue(
            int(settings.get("crop_margin", 0))
        )
        self.open_output_folder_checkbox.setChecked(
            settings.get("open_output_folder", False)
        )
        self.auto_crop_checkbox.setChecked(
            settings.get("crop_svg", False)
        )

    # ==========================================================
    # Signals
    # ==========================================================

    def connect_signals(self) -> None:

        self.output_folder_name_line.textChanged.connect(
            self.output_folder_name_changed
        )
        self.svg_name_line.textChanged.connect(
            self.svg_name_changed
        )
        self.crop_margin_spinbox.valueChanged.connect(
            self.crop_margin_changed
        )
        self.open_output_folder_checkbox.toggled.connect(
            self.open_output_folder_changed
        )
        self.auto_crop_checkbox.toggled.connect(
            self.auto_crop_changed
        )
        self.ok_button.clicked.connect(self._on_ok)
        self.about_button.clicked.connect(self._open_about)

    # ==========================================================
    # Handlers
    # ==========================================================

    def output_folder_name_changed(self, text: str) -> None:

        settings.set("output_folder_name", text.strip())

    def svg_name_changed(self, text: str) -> None:

        settings.set("svg_name", text.strip())

    def crop_margin_changed(self, value: int) -> None:

        settings.set("crop_margin", value)

    def open_output_folder_changed(self, checked: bool) -> None:

        settings.set("open_output_folder", checked)

    def auto_crop_changed(self, checked: bool) -> None:

        settings.set("crop_svg", checked)

    def save_settings(self) -> None:
        """将当前控件值显式提交到 settings（OK 时调用，作为兜底提交）。

        控件已通过信号实时写回 settings，这里再统一提交一次，
        确保即使个别控件信号未触发也已落盘。
        """

        self.output_folder_name_changed(self.output_folder_name_line.text())
        self.svg_name_changed(self.svg_name_line.text())
        self.crop_margin_changed(self.crop_margin_spinbox.value())
        self.open_output_folder_changed(
            self.open_output_folder_checkbox.isChecked()
        )
        self.auto_crop_changed(self.auto_crop_checkbox.isChecked())

    def _on_ok(self) -> None:

        self.save_settings()
        self.dialog.accept()

    def _open_about(self) -> None:
        """打开关于对话框（模态，置于设置对话框之上）。"""

        about = AboutDialog(self.dialog)
        about.exec()

    # ==========================================================
    # Window
    # ==========================================================

    def show(self) -> None:

        self.load_settings()
        self.dialog.show()

    def exec(self) -> int:

        self.load_settings()
        return self.dialog.exec()
