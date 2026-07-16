import sys
from pathlib import Path

from PySide6.QtCore import QFile, QUrl
from PySide6.QtGui import QDesktopServices, QIcon
from PySide6.QtUiTools import QUiLoader
from PySide6.QtWidgets import (
    QFileDialog,
    QPushButton,
    QLineEdit,
    QCheckBox,
    QTextBrowser,
    QProgressBar,
)

from config.settings import settings
from gui.settings_dialog import SettingsDialog
from gui.convert_worker import ConvertWorker
import gui.resources_rc  # 注册 Qt 资源（:/logo.png），供窗口图标使用


class MainWindow:

    def __init__(self) -> None:

        self.window = None

        self.ppt_path_edit = None
        self.output_path_edit = None

        self.browse_ppt_button = None
        self.browse_output_button = None

        self.output_to_input_checkbox = None

        self.settings_button = None
        self.convert_button = None

        self.progress_bar = None
        self.worker = None

        self.log_browser = None

        self.settings_dialog = None

        self.load_ui()
        self.load_widgets()
        self.load_settings()
        self.connect_signals()

        self.settings_dialog = SettingsDialog(self.window)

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

        ui_path = self._ui_path("mainwindow.ui")

        if not ui_path.exists():
            raise FileNotFoundError(f"UI file not found: {ui_path}")

        loader = QUiLoader()
        ui_file = QFile(str(ui_path))

        if not ui_file.open(QFile.ReadOnly):
            raise IOError(f"Cannot open UI file: {ui_path}")

        self.window = loader.load(ui_file)
        ui_file.close()

        if self.window is None:
            raise RuntimeError(
                "Failed to load UI — check mainwindow.ui widget definitions"
            )

        self.window.setWindowIcon(QIcon(":/logo.png"))

    def load_widgets(self) -> None:

        self.browse_ppt_button = self.window.findChild(
            QPushButton, "browsePptButton"
        )
        self.browse_output_button = self.window.findChild(
            QPushButton, "browseOutputButton"
        )
        self.ppt_path_edit = self.window.findChild(
            QLineEdit, "pptPathEdit"
        )
        self.output_path_edit = self.window.findChild(
            QLineEdit, "outputPathEdit"
        )
        self.output_to_input_checkbox = self.window.findChild(
            QCheckBox, "outputToInputFolderCheckBox"
        )
        self.settings_button = self.window.findChild(
            QPushButton, "settingsButton"
        )
        self.convert_button = self.window.findChild(
            QPushButton, "convertButton"
        )
        self.log_browser = self.window.findChild(
            QTextBrowser, "logBrowser"
        )
        self.progress_bar = self.window.findChild(
            QProgressBar, "progressBar"
        )

    # ==========================================================
    # Settings
    # ==========================================================

    def load_settings(self) -> None:

        self.output_to_input_checkbox.setChecked(
            settings.get("output_to_input_folder")
        )
        output_path = settings.get("output_path")
        if output_path:
            self.output_path_edit.setText(str(Path(output_path).resolve()))
        else:
            self.output_path_edit.setText("")
            self.log("Please select an output folder.")

        self.update_output_widgets()

    # ==========================================================
    # Signals
    # ==========================================================

    def connect_signals(self) -> None:

        self.browse_ppt_button.clicked.connect(self.browse_ppt)
        self.browse_output_button.clicked.connect(self.browse_output)
        self.output_to_input_checkbox.toggled.connect(
            self.output_to_input_changed
        )
        self.settings_button.clicked.connect(self.show_settings)
        self.convert_button.clicked.connect(self.convert)

    # ==========================================================
    # Browse
    # ==========================================================

    def browse_ppt(self) -> None:

        filename, _ = QFileDialog.getOpenFileName(
            self.window,
            "Select PowerPoint or PDF",
            "",
            "PowerPoint / PDF (*.ppt *.pptx *.pdf);;All Files (*.*)",
        )

        if not filename:
            return

        filename = str(Path(filename).resolve())

        self.ppt_path_edit.setText(filename)
        self.log(f"Input selected:\n{filename}")

    def browse_output(self) -> None:

        start_dir = self.output_path_edit.text().strip()

        if not Path(start_dir).is_dir():
            start_dir = settings.get("output_path")

        folder = QFileDialog.getExistingDirectory(
            self.window,
            "Select Output Folder",
            start_dir,
        )

        if not folder:
            return

        folder = str(Path(folder).resolve())

        self.output_path_edit.setText(folder)
        settings.set("output_path", folder)

        self.log(f"Output folder:\n{folder}")

    # ==========================================================
    # Output Folder
    # ==========================================================

    def update_output_widgets(self) -> None:
        """根据 Output to input folder 的状态，禁用/启用输出路径控件。"""

        use_input_folder = self.output_to_input_checkbox.isChecked()

        self.output_path_edit.setEnabled(not use_input_folder)
        self.browse_output_button.setEnabled(not use_input_folder)

    def output_to_input_changed(self, checked: bool) -> None:

        settings.set("output_to_input_folder", checked)
        self.update_output_widgets()

        if checked:
            self.log("Output folder will be created beside the PPT file.")
        else:
            self.log("Using custom output folder.")

    # ==========================================================
    # Utilities
    # ==========================================================

    def get_output_folder(self) -> str:
        """返回本次转换实际使用的输出目录（含 output_folder_name 子文件夹）。"""

        if self.output_to_input_checkbox.isChecked():

            ppt_path = self.ppt_path_edit.text().strip()

            if not ppt_path:
                return ""

            base = Path(ppt_path).parent
        else:
            base = Path(self.output_path_edit.text().strip())

        folder_name = settings.get("output_folder_name", "").strip()

        if folder_name:
            base = base / folder_name

        return str(base.resolve())

    # ==========================================================
    # Buttons
    # ==========================================================

    def show_settings(self) -> None:

        self.settings_dialog.exec()

    def convert(self) -> None:

        ppt_file = self.ppt_path_edit.text().strip()

        if not ppt_file:
            self.log("Please select a PPT or PDF file first.")
            return

        if not Path(ppt_file).is_file():
            self.log(f"File not found:\n{ppt_file}")
            return

        output_dir = self.get_output_folder()

        if not output_dir:
            self.log("Invalid output folder.")
            return

        self.log("=" * 40)
        self.log("Conversion started.")
        self.log(f"Input    : {ppt_file}")
        self.log(f"Output   : {output_dir}")
        self.log(f"Auto Crop: {settings.get('crop_svg')}")

        self.progress_bar.reset()

        self.worker = ConvertWorker(
            ppt_file, output_dir, crop=settings.get("crop_svg")
        )
        self.worker.progress.connect(self._on_progress)
        self.worker.finished.connect(self._on_finished)
        self.worker.error.connect(self._on_error)

        self.convert_button.setEnabled(False)
        self.worker.start()

    # ==========================================================
    # Worker callbacks
    # ==========================================================

    def _on_progress(self, done: int, total: int) -> None:

        self.progress_bar.setMaximum(total)
        self.progress_bar.setValue(done)

    def _on_finished(self) -> None:

        self.progress_bar.reset()
        self.convert_button.setEnabled(True)

        self.log("")
        self.log("Conversion finished.")
        self.log("=" * 40)

        if settings.get("open_output_folder"):
            output_dir = self.get_output_folder()
            if output_dir and Path(output_dir).is_dir():
                if not QDesktopServices.openUrl(QUrl.fromLocalFile(output_dir)):
                    self.log("Could not open output folder.")

    def _on_error(self, message: str) -> None:

        self.progress_bar.reset()
        self.convert_button.setEnabled(True)

        self.log(f"Conversion failed:\n{message}")
        self.log("=" * 40)

    # ==========================================================
    # Log
    # ==========================================================

    def log(self, message: str) -> None:

        self.log_browser.append(message)

    # ==========================================================
    # Window
    # ==========================================================

    def show(self) -> None:

        self.window.show()
