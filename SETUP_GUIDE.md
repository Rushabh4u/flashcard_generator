# Setup Guide - Flashcard Generator

## Prerequisites

1. **Python 3.10 or higher** - Check with: `python --version`
2. **FFmpeg** - Required for audio processing
   - Download from: https://ffmpeg.org/download.html
   - Or install via Chocolatey: `choco install ffmpeg`
   - Verify installation: `ffmpeg -version`

## Installation Steps

### 1. Install All Dependencies

Run the following command to install all required packages:

```powershell
pip install --user -r requirements.txt
```

This will install:
- ✅ Flask (web framework)
- ✅ Werkzeug (WSGI utilities)
- ✅ Jinja2 (templating)
- ✅ OpenAI Whisper (speech-to-text)
- ✅ PyTorch (deep learning)
- ✅ NumPy (numerical computing)
- ✅ KeyBERT (keyword extraction)
- ✅ Sentence Transformers (semantic search)
- ✅ scikit-learn (machine learning)
- ✅ SciPy (scientific computing)
- ✅ NLTK (natural language processing)
- ✅ yt-dlp (YouTube downloader)
- ✅ ReportLab (PDF generation)
- ✅ psutil (system utilities)

### 2. Verify Installation

Run the test script to verify all dependencies are installed:

```powershell
python test_dependencies.py
```

You should see all green checkmarks (✅).

### 3. Run the Application

Start the Flask server:

```powershell
python app.py
```

The application will:
- Start on http://127.0.0.1:5000/
- Automatically open in your default browser
- Be ready to process videos!

## Troubleshooting

### Issue: "No module named 'yt_dlp'"
**Solution**: Run `pip install --user yt-dlp`

### Issue: "FFmpeg not found"
**Solution**: 
1. Download FFmpeg from https://ffmpeg.org/download.html
2. Extract to a folder (e.g., `C:\ffmpeg`)
3. Add to PATH: System Properties → Environment Variables → Path → Add `C:\ffmpeg\bin`
4. Restart terminal and verify: `ffmpeg -version`

### Issue: "Access is denied" during installation
**Solution**: Use `--user` flag: `pip install --user -r requirements.txt`

### Issue: PyTorch installation fails
**Solution**: 
1. Visit https://pytorch.org/get-started/locally/
2. Select your system configuration
3. Install using the provided command
4. Then run `pip install --user -r requirements.txt` again

### Issue: Out of memory during processing
**Solution**: 
- The app automatically selects Whisper model based on available RAM
- For large videos, consider using a smaller Whisper model (edit `services/transcribe.py`)
- Close other applications to free up memory

## Usage Tips

1. **YouTube Videos**: 
   - Paste the full YouTube URL
   - Works with public videos only
   - Age-restricted videos may not work

2. **File Upload**:
   - Supports: MP4, MP3, WAV, M4A, WebM
   - Max file size: 500MB
   - Longer videos take more time to process

3. **Translation**:
   - Non-English videos are automatically translated to English
   - This ensures better keyword extraction and flashcard quality

4. **Processing Time**:
   - Short videos (<5 min): 1-2 minutes
   - Medium videos (5-20 min): 3-5 minutes
   - Long videos (>20 min): 5-15 minutes
   - First run downloads AI models (~500MB)

## Features

✅ **Full Transcript Processing** - No content truncation
✅ **Intelligent Flashcards** - Context-aware Q&A generation
✅ **Video-Specific Keywords** - Extracted from actual content
✅ **Scrollable Transcript** - View complete translation
✅ **PDF Export** - Download formatted flashcards
✅ **Quiz Generation** - Test your knowledge
✅ **Progress Tracking** - Study plan and statistics

## System Requirements

- **RAM**: Minimum 4GB (8GB recommended)
- **Storage**: 2GB free space (for AI models)
- **Internet**: Required for YouTube downloads and first-time model downloads
- **OS**: Windows 10/11, macOS, or Linux

## Support

If you encounter any issues:
1. Check `test_dependencies.py` output
2. Verify FFmpeg is installed: `ffmpeg -version`
3. Check Python version: `python --version` (should be 3.10+)
4. Review error messages in the terminal
5. Try with a shorter video first to isolate the issue

## Performance Notes

- First run downloads AI models (one-time, ~500MB)
- Models are cached for future use
- Processing time scales with video length
- GPU acceleration is used if available (CUDA)
- CPU-only mode works but is slower
