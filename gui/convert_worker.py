from PySide6.QtCore import QThread, Signal

from core.converter import convert


class ConvertWorker(QThread):
    """GUI 层线程胶水：在工作线程中运行纯逻辑 convert()，经信号回传进度与结果。

    遵循 DEC-01：core 不依赖 Qt；线程与信号逻辑独占本模块。
    """

    progress = Signal(int, int)   # done, total
    finished = Signal()
    error = Signal(str)

    def __init__(self, ppt_file: str, output_dir: str, crop: bool) -> None:

        super().__init__()

        self.ppt_file = ppt_file
        self.output_dir = output_dir
        self.crop = crop

    def run(self) -> None:

        try:
            convert(
                self.ppt_file,
                self.output_dir,
                crop=self.crop,
                progress_callback=self.progress.emit,
            )
            self.finished.emit()
        except Exception as exc:
            self.error.emit(str(exc))
