# -*- coding: utf-8 -*-
"""
VocalSplit Simple — Standalone AI Vocal & Music Separator GUI
GitHub-ready single-feature app powered by audio-separator + PySide6.
Model: UVR-MDX-NET-Inst_HQ_3.onnx (~64 MB balanced medium model, stored locally in ./models).
"""
import os
import sys
import shutil
import subprocess
import traceback

from PySide6.QtCore import Qt, QThread, QTimer, Signal
from PySide6.QtGui import QDragEnterEvent, QDropEvent
from PySide6.QtWidgets import (
    QApplication,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

APP_DIR = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(APP_DIR, "models")
OUTPUT_DIR = os.path.join(APP_DIR, "output")
os.makedirs(MODELS_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Keep all AI model caches portable inside this folder
os.environ.setdefault("TORCH_HOME", os.path.join(MODELS_DIR, "torch"))
os.environ.setdefault("HF_HOME", os.path.join(MODELS_DIR, "hf"))

# Balanced medium model (~64 MB ONNX — fast on both GPU and CPU)
DEFAULT_MODEL = "UVR-MDX-NET-Inst_HQ_3.onnx"
MODEL_FRIENDLY = "MDX-Net Inst HQ 3 (~64 MB, Balanced Medium)"
MODEL_LOCAL_PATH = os.path.join(MODELS_DIR, DEFAULT_MODEL)


def is_model_downloaded() -> bool:
    return os.path.isfile(MODEL_LOCAL_PATH) and os.path.getsize(MODEL_LOCAL_PATH) > 1024 * 1024


def detect_gpu_label():
    try:
        import torch
        if torch.cuda.is_available():
            name = torch.cuda.get_device_name(0)
            vram = torch.cuda.get_device_properties(0).total_memory / (1024 ** 3)
            return f"GPU: {name} ({vram:.1f} GB VRAM)", True
    except Exception:
        pass
    return "CPU Mode (No CUDA GPU detected)", False


class ModelDownloadWorker(QThread):
    status = Signal(str)
    finished_ok = Signal()
    failed = Signal(str)

    def __init__(self, model_name: str):
        super().__init__()
        self.model_name = model_name

    def run(self):
        try:
            self.status.emit(f"Downloading {MODEL_FRIENDLY} to ./models...")
            from audio_separator.separator import Separator

            sep = Separator(
                model_file_dir=MODELS_DIR,
                output_dir=OUTPUT_DIR,
                output_format="WAV",
            )
            if hasattr(sep, "download_model_files"):
                sep.download_model_files(self.model_name)
            else:
                sep.load_model(model_filename=self.model_name)
            self.finished_ok.emit()
        except Exception as exc:
            self.failed.emit(f"{exc}\n\n{traceback.format_exc()}")


class SeparateWorker(QThread):
    status = Signal(str)
    progress = Signal(int)
    finished_ok = Signal(str, str, str)  # vocals_path, music_path, out_folder
    failed = Signal(str)

    def __init__(self, input_path: str, out_dir: str, model_name: str):
        super().__init__()
        self.input_path = input_path
        self.out_dir = out_dir
        self.model_name = model_name

    def run(self):
        try:
            self.progress.emit(5)
            self.status.emit("Loading AI separator & local model...")

            from audio_separator.separator import Separator

            base_name = os.path.splitext(os.path.basename(self.input_path))[0]
            job_dir = os.path.join(self.out_dir, base_name)
            os.makedirs(job_dir, exist_ok=True)

            sep = Separator(
                model_file_dir=MODELS_DIR,
                output_dir=job_dir,
                output_format="WAV",
            )

            self.progress.emit(15)
            self.status.emit(f"Loading model ({self.model_name})...")
            sep.load_model(model_filename=self.model_name)

            self.progress.emit(40)
            self.status.emit("Separating Vocals & Music... Please wait.")
            outputs = sep.separate(self.input_path)

            self.progress.emit(90)
            vocals_path = ""
            music_path = ""
            for fn in outputs or []:
                full = fn if os.path.isabs(fn) else os.path.join(job_dir, fn)
                low = os.path.basename(full).lower()
                if "vocal" in low:
                    vocals_path = full
                elif "instrumental" in low or "no_vocal" in low or "music" in low:
                    music_path = full

            # Rename to crisp friendly filenames inside job_dir
            final_voc = os.path.join(job_dir, f"{base_name}_Vocals.wav")
            final_mus = os.path.join(job_dir, f"{base_name}_Music.wav")
            if vocals_path and os.path.exists(vocals_path) and os.path.abspath(vocals_path) != os.path.abspath(final_voc):
                shutil.move(vocals_path, final_voc)
                vocals_path = final_voc
            if music_path and os.path.exists(music_path) and os.path.abspath(music_path) != os.path.abspath(final_mus):
                shutil.move(music_path, final_mus)
                music_path = final_mus

            self.progress.emit(100)
            self.status.emit("Done! Vocals & Music saved.")
            self.finished_ok.emit(vocals_path, music_path, job_dir)
        except Exception as exc:
            err = f"{exc}\n\n{traceback.format_exc()}"
            self.failed.emit(err)


class DropZone(QFrame):
    file_dropped = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAcceptDrops(True)
        self.setObjectName("DropZone")
        self.setCursor(Qt.PointingHandCursor)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(20, 26, 20, 26)
        lay.setSpacing(6)
        lay.setAlignment(Qt.AlignCenter)

        self.lbl_icon = QLabel("🎵")
        self.lbl_icon.setAlignment(Qt.AlignCenter)
        self.lbl_icon.setStyleSheet("font-size: 34px; background: transparent;")

        self.lbl_title = QLabel("Drag & Drop Audio / Video Here")
        self.lbl_title.setAlignment(Qt.AlignCenter)
        self.lbl_title.setStyleSheet("font-size: 15px; font-weight: 600; color: #f1f5f9; background: transparent;")

        self.lbl_sub = QLabel("or click Browse — MP3, WAV, FLAC, M4A, MP4, MKV")
        self.lbl_sub.setAlignment(Qt.AlignCenter)
        self.lbl_sub.setStyleSheet("font-size: 12px; color: #94a3b8; background: transparent;")

        lay.addWidget(self.lbl_icon)
        lay.addWidget(self.lbl_title)
        lay.addWidget(self.lbl_sub)

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            self.setProperty("drag", True)
            self.style().unpolish(self)
            self.style().polish(self)

    def dragLeaveEvent(self, event):
        self.setProperty("drag", False)
        self.style().unpolish(self)
        self.style().polish(self)

    def dropEvent(self, event: QDropEvent):
        self.setProperty("drag", False)
        self.style().unpolish(self)
        self.style().polish(self)
        urls = event.mimeData().urls()
        if urls:
            path = urls[0].toLocalFile()
            if path and os.path.isfile(path):
                self.file_dropped.emit(path)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("VocalSplit Simple — AI Vocal & Music Separator")
        self.setMinimumSize(560, 470)
        self.resize(620, 510)
        self.input_path = ""
        self.last_out_dir = ""
        self.worker = None
        self.dl_worker = None
        self.model_ready = is_model_downloaded()

        gpu_text, has_gpu = detect_gpu_label()

        root = QWidget()
        self.setCentralWidget(root)
        lay = QVBoxLayout(root)
        lay.setContentsMargins(24, 22, 24, 22)
        lay.setSpacing(12)

        # Header
        hdr = QHBoxLayout()
        title_col = QVBoxLayout()
        title_col.setSpacing(2)
        lbl_h = QLabel("VocalSplit Simple")
        lbl_h.setStyleSheet("font-size: 20px; font-weight: 700; color: #f8fafc;")
        lbl_m = QLabel(f"Model: {MODEL_FRIENDLY}")
        lbl_m.setStyleSheet("font-size: 12px; color: #94a3b8;")
        title_col.addWidget(lbl_h)
        title_col.addWidget(lbl_m)
        hdr.addLayout(title_col)
        hdr.addStretch()

        badge = QLabel(gpu_text)
        badge_color = "#065f46" if has_gpu else "#334155"
        badge_fg = "#6ee7b7" if has_gpu else "#cbd5e1"
        badge.setStyleSheet(
            f"background: {badge_color}; color: {badge_fg}; padding: 5px 10px; "
            f"border-radius: 10px; font-size: 11px; font-weight: 600;"
        )
        hdr.addWidget(badge, 0, Qt.AlignTop)
        lay.addLayout(hdr)

        # Model status & download bar
        model_bar = QFrame()
        model_bar.setObjectName("ModelBar")
        mb_lay = QHBoxLayout(model_bar)
        mb_lay.setContentsMargins(12, 8, 12, 8)
        mb_lay.setSpacing(10)

        self.lbl_model_status = QLabel()
        self.lbl_model_status.setStyleSheet("font-size: 12px; color: #cbd5e1; background: transparent;")
        mb_lay.addWidget(self.lbl_model_status, 1)

        self.btn_download_model = QPushButton("Download Model")
        self.btn_download_model.setFixedHeight(28)
        self.btn_download_model.setCursor(Qt.PointingHandCursor)
        self.btn_download_model.clicked.connect(self._start_model_download)
        mb_lay.addWidget(self.btn_download_model)
        lay.addWidget(model_bar)

        # Drop Zone
        self.drop_zone = DropZone()
        self.drop_zone.file_dropped.connect(self._set_input_file)
        self.drop_zone.mousePressEvent = lambda _e: self._browse_file()
        lay.addWidget(self.drop_zone, 1)

        # Action buttons row
        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)

        self.btn_browse = QPushButton("Browse File")
        self.btn_browse.setFixedHeight(40)
        self.btn_browse.setCursor(Qt.PointingHandCursor)
        self.btn_browse.clicked.connect(self._browse_file)

        self.btn_sep = QPushButton("Separate Vocals & Music")
        self.btn_sep.setObjectName("PrimaryBtn")
        self.btn_sep.setFixedHeight(40)
        self.btn_sep.setCursor(Qt.PointingHandCursor)
        self.btn_sep.setEnabled(False)
        self.btn_sep.clicked.connect(self._start_separate)

        btn_row.addWidget(self.btn_browse, 1)
        btn_row.addWidget(self.btn_sep, 2)
        lay.addLayout(btn_row)

        # Status & Progress
        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.progress.setTextVisible(False)
        self.progress.setFixedHeight(8)
        lay.addWidget(self.progress)

        self.lbl_status = QLabel("Ready — select an audio or video file to begin.")
        self.lbl_status.setStyleSheet("font-size: 12px; color: #cbd5e1;")
        self.lbl_status.setWordWrap(True)
        lay.addWidget(self.lbl_status)

        # Output shortcuts row
        out_row = QHBoxLayout()
        out_row.setSpacing(10)
        self.btn_open_out = QPushButton("Open Output Folder")
        self.btn_open_out.setFixedHeight(34)
        self.btn_open_out.setCursor(Qt.PointingHandCursor)
        self.btn_open_out.clicked.connect(self._open_output_dir)
        out_row.addWidget(self.btn_open_out)
        out_row.addStretch()
        lay.addLayout(out_row)

        self.setStyleSheet("""
            QMainWindow, QWidget {
                background-color: #0f1117;
                color: #e2e8f0;
                font-family: "Segoe UI", Arial, sans-serif;
            }
            #ModelBar {
                background-color: #161a24;
                border: 1px solid #262d3d;
                border-radius: 10px;
            }
            #DropZone {
                background-color: #161a24;
                border: 2px dashed #334155;
                border-radius: 14px;
            }
            #DropZone[drag="true"] {
                border-color: #6366f1;
                background-color: #1e2438;
            }
            QPushButton {
                background-color: #1e2433;
                color: #e2e8f0;
                border: 1px solid #334155;
                border-radius: 10px;
                padding: 0px 14px;
                font-size: 12px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #293145;
            }
            QPushButton:disabled {
                color: #64748b;
            }
            #PrimaryBtn {
                background-color: #4f46e5;
                border: none;
                color: #ffffff;
                font-size: 13px;
            }
            #PrimaryBtn:hover {
                background-color: #6366f1;
            }
            #PrimaryBtn:disabled {
                background-color: #2d3150;
                color: #6b7280;
            }
            QProgressBar {
                background-color: #1e2433;
                border-radius: 4px;
            }
            QProgressBar::chunk {
                background-color: #4f46e5;
                border-radius: 4px;
            }
        """)

        self._refresh_model_ui()
        if not self.model_ready:
            # Auto-download the balanced medium model right after the window opens
            QTimer.singleShot(350, self._start_model_download)

    def _refresh_model_ui(self):
        if self.model_ready:
            size_mb = os.path.getsize(MODEL_LOCAL_PATH) / (1024 * 1024)
            self.lbl_model_status.setText(f"✅ Model Ready: {DEFAULT_MODEL} ({size_mb:.1f} MB in ./models)")
            self.btn_download_model.setVisible(False)
        else:
            self.lbl_model_status.setText(f"⬇ Model not downloaded yet: {DEFAULT_MODEL}")
            self.btn_download_model.setVisible(True)
            self.btn_download_model.setEnabled(True)

    def _start_model_download(self):
        if self.dl_worker is not None and self.dl_worker.isRunning():
            return
        self.btn_download_model.setVisible(True)
        self.btn_download_model.setEnabled(False)
        self.btn_sep.setEnabled(False)
        self.progress.setRange(0, 0)  # indeterminate while downloading
        self.lbl_model_status.setText(f"Downloading {DEFAULT_MODEL} (~64 MB) to ./models...")
        self.lbl_status.setText("First-time setup: downloading balanced medium model...")

        self.dl_worker = ModelDownloadWorker(DEFAULT_MODEL)
        self.dl_worker.status.connect(self.lbl_status.setText)
        self.dl_worker.finished_ok.connect(self._on_model_downloaded)
        self.dl_worker.failed.connect(self._on_model_download_failed)
        self.dl_worker.start()

    def _on_model_downloaded(self):
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.model_ready = is_model_downloaded()
        self._refresh_model_ui()
        self.lbl_status.setText("Model downloaded and ready! Select an audio or video file.")
        if self.input_path:
            self.btn_sep.setEnabled(True)

    def _on_model_download_failed(self, err_text: str):
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.model_ready = False
        self._refresh_model_ui()
        self.lbl_status.setText("Model download failed. Check internet and click 'Download Model'.")
        QMessageBox.warning(self, "Model Download Failed", err_text[:1200])

    def _browse_file(self):
        filt = "Audio/Video Files (*.mp3 *.wav *.flac *.m4a *.ogg *.aac *.mp4 *.mkv *.mov *.webm);;All Files (*)"
        path, _ = QFileDialog.getOpenFileName(self, "Select Audio or Video", "", filt)
        if path:
            self._set_input_file(path)

    def _set_input_file(self, path: str):
        self.input_path = path
        name = os.path.basename(path)
        size_mb = os.path.getsize(path) / (1024 * 1024)
        self.drop_zone.lbl_icon.setText("✅")
        self.drop_zone.lbl_title.setText(name)
        self.drop_zone.lbl_sub.setText(f"{size_mb:.2f} MB — Ready to separate")
        downloading = self.dl_worker is not None and self.dl_worker.isRunning()
        self.btn_sep.setEnabled(not downloading)
        self.lbl_status.setText(f"Selected: {name}")
        self.progress.setValue(0)

    def _start_separate(self):
        if not self.input_path or not os.path.isfile(self.input_path):
            return
        self.btn_sep.setEnabled(False)
        self.btn_browse.setEnabled(False)
        self.progress.setRange(0, 100)
        self.progress.setValue(2)
        self.lbl_status.setText("Starting separation...")

        self.worker = SeparateWorker(self.input_path, OUTPUT_DIR, DEFAULT_MODEL)
        self.worker.status.connect(self.lbl_status.setText)
        self.worker.progress.connect(self.progress.setValue)
        self.worker.finished_ok.connect(self._on_done)
        self.worker.failed.connect(self._on_error)
        self.worker.start()

    def _on_done(self, voc_path: str, mus_path: str, job_dir: str):
        self.last_out_dir = job_dir
        self.model_ready = is_model_downloaded()
        self._refresh_model_ui()
        self.btn_sep.setEnabled(True)
        self.btn_browse.setEnabled(True)
        self.lbl_status.setText(
            f"Completed! Saved:\n• {os.path.basename(voc_path)}\n• {os.path.basename(mus_path)}"
        )

    def _on_error(self, err_text: str):
        self.btn_sep.setEnabled(True)
        self.btn_browse.setEnabled(True)
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.lbl_status.setText("Separation failed. Check error details.")
        QMessageBox.critical(self, "Error", err_text[:1800])

    def _open_output_dir(self):
        target = self.last_out_dir if (self.last_out_dir and os.path.isdir(self.last_out_dir)) else OUTPUT_DIR
        if sys.platform.startswith("win"):
            os.startfile(target)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", target])
        else:
            subprocess.Popen(["xdg-open", target])


def main():
    app = QApplication(sys.argv)
    win = MainWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
