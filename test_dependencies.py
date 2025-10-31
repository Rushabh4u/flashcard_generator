#!/usr/bin/env python
"""Test if all required dependencies are installed."""

import sys

def test_imports():
    """Test importing all required modules."""
    errors = []
    
    modules = [
        ('flask', 'Flask'),
        ('werkzeug', 'Werkzeug'),
        ('jinja2', 'Jinja2'),
        ('whisper', 'OpenAI Whisper'),
        ('torch', 'PyTorch'),
        ('numpy', 'NumPy'),
        ('keybert', 'KeyBERT'),
        ('sentence_transformers', 'Sentence Transformers'),
        ('sklearn', 'scikit-learn'),
        ('scipy', 'SciPy'),
        ('nltk', 'NLTK'),
        ('yt_dlp', 'yt-dlp'),
        ('reportlab', 'ReportLab'),
        ('psutil', 'psutil'),
    ]
    
    print("Testing dependencies...\n")
    
    for module_name, display_name in modules:
        try:
            __import__(module_name)
            print(f"✅ {display_name:30} - OK")
        except ImportError as e:
            print(f"❌ {display_name:30} - MISSING")
            errors.append((display_name, str(e)))
    
    print("\n" + "="*60)
    
    if errors:
        print(f"\n❌ {len(errors)} dependencies are missing:\n")
        for name, error in errors:
            print(f"  - {name}: {error}")
        return False
    else:
        print("\n✅ All dependencies installed successfully!")
        return True

if __name__ == "__main__":
    success = test_imports()
    sys.exit(0 if success else 1)
