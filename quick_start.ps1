# Quick Start Script for Flashcard Generator
# This script checks dependencies and starts the application

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Flashcard Generator - Quick Start" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check Python
Write-Host "Checking Python..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Python not found. Please install Python 3.10 or higher." -ForegroundColor Red
    exit 1
}

# Check FFmpeg
Write-Host "Checking FFmpeg..." -ForegroundColor Yellow
try {
    $ffmpegVersion = ffmpeg -version 2>&1 | Select-Object -First 1
    Write-Host "✅ FFmpeg installed" -ForegroundColor Green
} catch {
    Write-Host "⚠️  FFmpeg not found. Audio processing may fail." -ForegroundColor Yellow
    Write-Host "   Install from: https://ffmpeg.org/download.html" -ForegroundColor Yellow
}

# Test dependencies
Write-Host ""
Write-Host "Testing dependencies..." -ForegroundColor Yellow
python test_dependencies.py

if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "❌ Some dependencies are missing!" -ForegroundColor Red
    Write-Host "   Run: pip install --user -r requirements.txt" -ForegroundColor Yellow
    Write-Host ""
    $install = Read-Host "Install dependencies now? (y/n)"
    if ($install -eq "y" -or $install -eq "Y") {
        Write-Host "Installing dependencies..." -ForegroundColor Yellow
        pip install --user -r requirements.txt
        Write-Host ""
        Write-Host "Testing again..." -ForegroundColor Yellow
        python test_dependencies.py
    } else {
        exit 1
    }
}

# Start the application
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Starting Flashcard Generator..." -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "The application will open in your browser at:" -ForegroundColor Green
Write-Host "http://127.0.0.1:5000/" -ForegroundColor Green
Write-Host ""
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Yellow
Write-Host ""

python app.py
