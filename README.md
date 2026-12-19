# VocalSplit Simple

A lightweight, single-feature desktop GUI to separate **Vocals** and **Music (Instrumental)** from any audio or video file using AI.

## Features
- **One-Click Portable Setup (`start.bat`)**: Creates a local `.venv` inside this folder, auto-detects NVIDIA GPU (`CUDA 12.1`) or falls back to CPU, and keeps all models inside `./models`.
- **Auto-Download Balanced Medium Model**: Uses **`UVR-MDX-NET-Inst_HQ_3.onnx`** (`~64 MB` — fast on both GPU and CPU). Automatically downloads to `./models` when the app opens (with a **Download Model** retry button if offline).
- **Simple Drag & Drop UI**: Drop MP3, WAV, FLAC, M4A, MP4, or MKV and get clean `_Vocals.wav` and `_Music.wav` files in `./output`.

## Quick Start (Windows)
1. Install **Python 3.10 or 3.11** (check *"Add Python to PATH"*) and **FFmpeg** (for MP3/MP4 support).
2. Double-click **`start.bat`**.
   - First run sets up `.venv`, PyTorch (CUDA 12.1 or CPU), `audio-separator`, and `PySide6` inside this folder.
   - When the app opens, it automatically downloads the balanced medium model (`~64 MB`) into `./models`.
3. Drag & drop your audio/video file and click **Separate Vocals & Music**.

## Folder Structure
```text
VocalSplit-Simple/
├── app.py             # PySide6 GUI, auto model downloader & separation worker
├── start.bat          # 1-click portable installer & launcher
├── requirements.txt   # Core Python dependencies
├── models/            # Auto-created local model cache
└── output/            # Separated _Vocals.wav & _Music.wav files
```

## License
MIT
