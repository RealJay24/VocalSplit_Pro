<div align="center">🎵 VocalSplit ProOne-Click AI Vocal & Music Separator for WindowsSeparate crisp Vocals and clean Music (Instrumental) from any audio or video file — portable .venv, auto GPU/CPU setup, and automatic ~64 MB model download.<p>
<a href="https://github.com/RealJay24/VocalSplit_Pro">
<img src="https://img.shields.io/badge/Platform-Windows%2010%20%2F%2011-0078D6?style=for-the-badge&logo=windows&logoColor=white" alt="Windows" />
</a>
<img src="https://img.shields.io/badge/Python-3.10%20%7C%203.11-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
<img src="https://img.shields.io/badge/UI-PySide6%20Dark-41CD52?style=for-the-badge&logo=qt&logoColor=white" alt="PySide6" />
<img src="https://img.shields.io/badge/Compute-CUDA%2012.1%20%2F%20CPU-76B900?style=for-the-badge&logo=nvidia&logoColor=white" alt="CUDA/CPU" />
<img src="https://img.shields.io/badge/License-MIT-F59E0B?style=for-the-badge" alt="MIT License" />
</p><p>
<img src="https://img.shields.io/github/stars/RealJay24/VocalSplit_Pro?style=flat-square&color=8B5CF6" alt="Stars" />
<img src="https://img.shields.io/github/repo-size/RealJay24/VocalSplit_Pro?style=flat-square&color=06B6D4" alt="Repo Size" />
<img src="https://img.shields.io/github/last-commit/RealJay24/VocalSplit_Pro?style=flat-square&color=10B981" alt="Last Commit" />
</p><br />✨ Features • 📊 Code Breakdown • 🚀 Quick Start • 🧠 Model Info • 📁 Folder Structure</div><br />✨ FeaturesFeatureDetails🎯 Single-Click Setupstart.bat creates a local .venv inside this folder so your system Python stays clean.⚡ Auto GPU / CPU DetectionChecks nvidia-smi automatically and installs CUDA 12.1 PyTorch on NVIDIA GPUs, or CPU fallback otherwise.📥 Auto Model DownloadOn first launch, the app automatically downloads the balanced medium model into ./models (with a Download Model retry button if offline).🖱️ Drag & Drop Dark GUIClean PySide6 interface supporting MP3, WAV, FLAC, M4A, OGG, AAC, MP4, MKV, MOV, and WEBM.💾 Portable CacheModels and caches (TORCH_HOME, HF_HOME) stay right inside ./models — nothing hidden on C:\.🎧 Clean WAV OutputSaves neatly named <filename>_Vocals.wav and <filename>_Music.wav inside ./output/<filename>/.📊 Code BreakdownLanguageFileShareBadgePythonapp.py89.1%Batchfilestart.bat10.9%Live GitHub Languages Stats:🔄 How It Worksflowchart LR
    A["Double-click start.bat"] --> B["Creates local .venv & detects NVIDIA GPU"]
    B --> C["Installs PyTorch (CUDA 12.1 / CPU) + PySide6"]
    C --> D["Opens VocalSplit GUI"]
    D --> E["Auto-downloads ~64 MB model to ./models"]
    E --> F["Drop audio/video → Vocals.wav & Music.wav"]
🚀 Quick StartPrerequisites (one-time on Windows):Install Python 3.10 or 3.11 (check ✅ "Add Python to PATH").Install FFmpeg (needed for MP3, M4A, and video formats like MP4/MKV).Download this repository: click the green <> Code button above → Download ZIP → Extract All.Run start.bat (double-click).First launch sets up .venv and dependencies inside the folder, then opens the app and auto-downloads the model (~64 MB).Every launch after that opens the GUI instantly!Separate: Drag & drop your audio or video file and click Separate Vocals & Music.🧠 Model InfoPropertyValueModel FileUVR-MDX-NET-Inst_HQ_3.onnxTierBalanced Medium (Fast on both GPU & CPU)Approx. Size~64 MBOutput StemsVocals (_Vocals.wav) & Music / Instrumental (_Music.wav)Local Path./models/UVR-MDX-NET-Inst_HQ_3.onnx📁 Folder StructureVocalSplit_Pro/
├── app.py             # PySide6 dark GUI, auto model downloader & separation worker
├── start.bat          # 1-click portable installer & CUDA/CPU launcher
├── requirements.txt   # Core Python dependencies (PySide6, soundfile)
├── .gitignore         # Keeps .venv, models/, and output/ out of Git
├── models/            # Auto-created local model cache
└── output/            # Auto-created folder with _Vocals.wav & _Music.wav
📄 LicenseReleased under the MIT License — free to use, modify, and share.<div align="center">Built with ❤️ using Python, PySide6, and python-audio-separator</div>
