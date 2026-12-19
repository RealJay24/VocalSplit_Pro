@echo off
setlocal EnableExtensions
title VocalSplit Simple - Portable Auto Setup & Launcher
cd /d "%~dp0"

set "VENV_DIR=%~dp0.venv"
set "MODELS_DIR=%~dp0models"
set "TORCH_HOME=%MODELS_DIR%\torch"
set "HF_HOME=%MODELS_DIR%\hf"
set "PIP_CACHE_DIR=%~dp0.pip_cache"

if not exist "%MODELS_DIR%" mkdir "%MODELS_DIR%"
if not exist "%~dp0output" mkdir "%~dp0output"

:: 1. Verify Python is installed
where python >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python 3.10+ not found in PATH!
    echo Install Python 3.10 or 3.11 from https://www.python.org/downloads/
    echo (Check "Add Python to PATH" during installation.)
    pause
    exit /b 1
)

:: 2. Create local isolated .venv inside this folder on first run
if not exist "%VENV_DIR%\Scripts\python.exe" (
    echo ========================================================
    echo  First-time setup: Creating local .venv in this folder
    echo  Everything (PyTorch, CUDA, models) stays portable here!
    echo ========================================================
    python -m venv "%VENV_DIR%"
    if errorlevel 1 (
        echo [ERROR] Failed to create virtual environment.
        pause
        exit /b 1
    )

    call "%VENV_DIR%\Scripts\activate.bat"
    python -m pip install --upgrade pip

    :: Auto-detect NVIDIA GPU
    where nvidia-smi >nul 2>&1
    if errorlevel 1 (
        echo [INFO] No NVIDIA GPU detected. Installing CPU PyTorch...
        pip install torch torchaudio --index-url https://download.pytorch.org/whl/cpu
        pip install -r requirements.txt audio-separator[cpu]
    ) else (
        echo [INFO] NVIDIA GPU detected! Installing CUDA 12.1 PyTorch...
        pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu121
        pip install -r requirements.txt audio-separator[gpu]
    )
    if errorlevel 1 (
        echo [ERROR] Dependency installation failed.
        pause
        exit /b 1
    )
    echo.
    echo [OK] Setup complete! Launching VocalSplit Simple...
) else (
    call "%VENV_DIR%\Scripts\activate.bat"
)

python "%~dp0app.py"
if errorlevel 1 (
    echo.
    echo [ERROR] App closed with an error.
    pause
)
endlocal
