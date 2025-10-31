Write-Host "Starting Smart Flashcard Builder..." -ForegroundColor Green

$env:YTDLP_COOKIEFILE = "D:\project final\cookies.txt"

if (Test-Path $env:YTDLP_COOKIEFILE) {
    Write-Host "✅ Cookies loaded" -ForegroundColor Green
} else {
    Write-Host "⚠️  No cookies - YouTube URLs may fail" -ForegroundColor Yellow
}

& .\.venv\Scripts\Activate.ps1
python app.py