# Smart Flashcard Builder from Video Lectures

Transform lecture videos or YouTube links into intelligent flashcards with AI-powered content extraction.

## ✨ Key Features

### 🎯 Core Functionality
- **Full Transcript Processing** - Processes complete video content (no truncation)
- **Intelligent Flashcard Generation** - Context-aware Q&A with semantic understanding
- **Video-Specific Keywords** - Extracted from actual content, not hardcoded assumptions
- **Multi-Language Support** - Auto-translates non-English videos to English
- **Scrollable Full Transcript** - View and review complete translated content

### 📊 Output Formats
- **PDF Export** - Download beautifully formatted flashcards
- **Interactive Quiz** - Test your knowledge with generated questions
- **Study Statistics** - Track progress and estimated mastery time

### 🤖 AI Technologies
- **OpenAI Whisper** - State-of-the-art speech recognition
- **KeyBERT** - Intelligent keyword extraction
- **Sentence Transformers** - Semantic similarity search
- **Context-Aware Generation** - Detects question types (What, How, Why, Benefits)

## 🚀 Quick Start

### Prerequisites
- Python 3.10 or higher
- FFmpeg (for audio processing)
  - Windows: `choco install ffmpeg`
  - Or download from https://ffmpeg.org/download.html

### Installation

**Option 1: Quick Start Script (Recommended)**
```powershell
.\quick_start.ps1
```

**Option 2: Manual Installation**
```bash
# Install dependencies
pip install --user -r requirements.txt

# Test installation
python test_dependencies.py

# Run the application
python app.py
```

The app will automatically open at http://127.0.0.1:5000/

## 📖 Usage

1. **Upload Video or Paste YouTube URL**
   - Supports: MP4, MP3, WAV, M4A, WebM
   - Max file size: 500MB
   - Works with public YouTube videos

2. **Wait for Processing**
   - Short videos (<5 min): 1-2 minutes
   - Medium videos (5-20 min): 3-5 minutes
   - Long videos (>20 min): 5-15 minutes

3. **Review Results**
   - View generated flashcards
   - Read full transcript (scrollable)
   - Check extracted keywords
   - See study statistics

4. **Export & Study**
   - Download PDF flashcards
   - Take practice quiz
   - Track your progress

## 🔧 Recent Improvements

See [IMPROVEMENTS.md](IMPROVEMENTS.md) for detailed changelog:
- ✅ Removed transcript truncation (was 8000 chars)
- ✅ Rewrote flashcard generation with semantic search
- ✅ Enhanced keyword extraction (video-specific)
- ✅ Fixed PDF export with markdown support
- ✅ Made transcript fully scrollable

## 📋 Requirements

All dependencies are listed in `requirements.txt`:
- Flask 3.0.3 (web framework)
- OpenAI Whisper (speech-to-text)
- PyTorch (deep learning)
- KeyBERT (keyword extraction)
- Sentence Transformers (semantic search)
- yt-dlp (YouTube downloader)
- ReportLab (PDF generation)
- And more...

## 🐛 Troubleshooting

See [SETUP_GUIDE.md](SETUP_GUIDE.md) for detailed troubleshooting.

**Common Issues:**
- **"No module named 'yt_dlp'"** → Run: `pip install --user yt-dlp`
- **"FFmpeg not found"** → Install FFmpeg and add to PATH
- **Out of memory** → Close other applications, app auto-selects model based on RAM

## 💡 Tips

- **First run** downloads AI models (~500MB, one-time)
- **Non-English videos** are auto-translated for better quality
- **Longer videos** take more time but generate more comprehensive flashcards
- **GPU acceleration** is used automatically if available

## 🔒 Security & Limits

- Results stored in-memory (not persistent)
- Uploaded files temporarily stored in `uploads/`
- Max upload size: 500MB
- For multi-user deployment, consider adding database

## 📄 License

This project uses open-source AI models and libraries. See individual package licenses for details.

## 🤝 Contributing

Contributions welcome! The codebase includes:
- `app.py` - Main Flask application
- `services/` - Core processing modules
- `templates/` - HTML templates
- `static/` - CSS and assets
- `utils/` - Helper functions

## 📞 Support

For issues or questions:
1. Check `test_dependencies.py` output
2. Review [SETUP_GUIDE.md](SETUP_GUIDE.md)
3. Verify FFmpeg installation
4. Try with a shorter video first
