"""PySide6 desktop GUI for speech2anki."""

from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtCore import QObject, QThread, Signal, Slot
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from speech2anki.config.settings import (
    FilterSettings,
    JlptLevel,
    PipelineSettings,
    ensure_default_config,
    load_settings,
)
from speech2anki.pipeline.orchestrator import run_pipeline
from speech2anki.pipeline.progress import ProgressEvent
from speech2anki.utils.logging import setup_logging
from speech2anki.utils.paths import default_db_path


class PipelineWorker(QObject):
    """Run the pipeline off the UI thread."""

    progress = Signal(object)
    finished = Signal(object)
    failed = Signal(str)

    def __init__(self, source: str, settings: PipelineSettings) -> None:
        super().__init__()
        self.source = source
        self.settings = settings

    @Slot()
    def run(self) -> None:
        try:

            def on_progress(event: ProgressEvent) -> None:
                self.progress.emit(event)

            result = run_pipeline(self.source, self.settings, progress=on_progress)
            self.finished.emit(result)
        except Exception as exc:
            self.failed.emit(str(exc))


class MainWindow(QMainWindow):
    """Simple speech2anki desktop window."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("speech2anki — spoken Japanese → Anki")
        self.resize(720, 520)
        self._thread: QThread | None = None
        self._worker: PipelineWorker | None = None

        ensure_default_config()
        self.settings = load_settings()

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        form = QFormLayout()
        self.input_edit = QLineEdit()
        self.input_edit.setPlaceholderText("Media file path or YouTube URL")
        browse_btn = QPushButton("Browse…")
        browse_btn.clicked.connect(self._browse)
        input_row = QHBoxLayout()
        input_row.addWidget(self.input_edit)
        input_row.addWidget(browse_btn)
        form.addRow("Input", input_row)

        self.model_combo = QComboBox()
        self.model_combo.addItems(
            ["tiny", "base", "small", "medium", "large-v3", "large-v3-turbo"]
        )
        self.model_combo.setCurrentText(self.settings.asr.model)
        form.addRow("Model", self.model_combo)

        self.device_combo = QComboBox()
        self.device_combo.addItems(["auto", "cpu", "cuda"])
        self.device_combo.setCurrentText(self.settings.asr.device)
        form.addRow("Device", self.device_combo)

        self.jlpt_combo = QComboBox()
        self.jlpt_combo.addItems(["(any)", "N5", "N4", "N3", "N2", "N1"])
        form.addRow("JLPT filter", self.jlpt_combo)

        self.output_edit = QLineEdit(str(self.settings.output_dir))
        out_browse = QPushButton("…")
        out_browse.clicked.connect(self._browse_output)
        out_row = QHBoxLayout()
        out_row.addWidget(self.output_edit)
        out_row.addWidget(out_browse)
        form.addRow("Output directory", out_row)

        layout.addLayout(form)

        self.generate_btn = QPushButton("Generate")
        self.generate_btn.clicked.connect(self._start)
        layout.addWidget(self.generate_btn)

        self.stage_label = QLabel("Ready")
        layout.addWidget(self.stage_label)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        layout.addWidget(self.progress_bar)

        self.eta_label = QLabel("")
        layout.addWidget(self.eta_label)

        self.cards_label = QLabel("Cards: 0")
        layout.addWidget(self.cards_label)

        self.log = QTextEdit()
        self.log.setReadOnly(True)
        layout.addWidget(self.log)

    def _browse(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Select media",
            "",
            "Media (*.mp4 *.mkv *.avi *.mp3 *.wav *.flac *.ogg);;All (*.*)",
        )
        if path:
            self.input_edit.setText(path)

    def _browse_output(self) -> None:
        path = QFileDialog.getExistingDirectory(self, "Output directory")
        if path:
            self.output_edit.setText(path)

    def _start(self) -> None:
        source = self.input_edit.text().strip()
        if not source:
            QMessageBox.warning(self, "Missing input", "Choose a file or paste a URL.")
            return

        settings = load_settings()
        settings.asr.model = self.model_combo.currentText()  # type: ignore[assignment]
        settings.asr.device = self.device_combo.currentText()  # type: ignore[assignment]
        settings.output_dir = Path(self.output_edit.text())
        jlpt_val = self.jlpt_combo.currentText()
        jlpt: list[JlptLevel] | None = (
            None if jlpt_val == "(any)" else [jlpt_val]  # type: ignore[list-item]
        )
        settings.filters = FilterSettings(
            jlpt=jlpt,
            ignore_proper_nouns=True,
            min_occurrences=1,
            dedupe=True,
        )
        if not settings.db_path.is_file():
            from speech2anki.cli.main import _init_db_with_seed

            _init_db_with_seed(settings.db_path or default_db_path())

        self.generate_btn.setEnabled(False)
        self.log.append(f"Starting: {source}")

        self._thread = QThread()
        self._worker = PipelineWorker(source, settings)
        self._worker.moveToThread(self._thread)
        self._thread.started.connect(self._worker.run)
        self._worker.progress.connect(self._on_progress)
        self._worker.finished.connect(self._on_finished)
        self._worker.failed.connect(self._on_failed)
        self._worker.finished.connect(self._thread.quit)
        self._worker.failed.connect(self._thread.quit)
        self._thread.start()

    @Slot(object)
    def _on_progress(self, event: ProgressEvent) -> None:
        self.stage_label.setText(f"{event.stage}: {event.message}")
        if event.fraction is not None:
            self.progress_bar.setValue(int(event.fraction * 100))
        if event.eta_seconds is not None:
            self.eta_label.setText(f"ETA ~{event.eta_seconds:.0f}s")
        self.cards_label.setText(f"Cards: {event.cards_so_far}")
        self.log.append(f"[{event.stage}] {event.message}")

    @Slot(object)
    def _on_finished(self, result: object) -> None:
        from speech2anki.cards.models import PipelineResult

        assert isinstance(result, PipelineResult)
        self.generate_btn.setEnabled(True)
        self.progress_bar.setValue(100)
        self.cards_label.setText(f"Cards: {len(result.cards)}")
        paths = "\n".join(str(p) for p in result.export_paths)
        self.log.append(f"Done.\n{paths}")
        QMessageBox.information(
            self,
            "Complete",
            f"Generated {len(result.cards)} cards.\n{paths}",
        )

    @Slot(str)
    def _on_failed(self, message: str) -> None:
        self.generate_btn.setEnabled(True)
        self.log.append(f"ERROR: {message}")
        QMessageBox.critical(self, "Pipeline failed", message)


def run_gui() -> None:
    """Launch the Qt application."""
    setup_logging("INFO")
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":  # pragma: no cover
    run_gui()
