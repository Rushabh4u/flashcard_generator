import shutil
if not shutil.which("ffmpeg"):
    raise RuntimeError("FFmpeg not found. Please install it and ensure it's on PATH.")

import whisper, re, psutil
from services.extract import extract_educational_keywords

def _enough_ram(min_gb=3.0):
    return psutil.virtual_memory().available / (1024**3) > min_gb

def transcribe_audio(path: str, language: str = "en"):
    # Use smaller model on CPU for faster processing
    import torch
    device = "cuda" if torch.cuda.is_available() else "cpu"
    
    if device == "cpu":
        # On CPU, use base model for speed
        model_name = "base"
        print(f"⚠️  CPU detected - using 'base' model for faster processing")
    else:
        # On GPU, can use larger model
        model_name = "medium" if _enough_ram(3.5) else "small"
    
    print(f"Using Whisper model: {model_name} on {device}")
    model = whisper.load_model(model_name, device=device)

    # Optimized settings for CPU performance
    result = model.transcribe(
        path,
        task="translate",
        language=language,
        beam_size=1 if device == "cpu" else 5,  # Reduce beam size on CPU
        best_of=1 if device == "cpu" else 5,    # Reduce best_of on CPU
        temperature=0.0,
        word_timestamps=False,  # Disable word timestamps - causes hanging on CPU
        compression_ratio_threshold=2.4,
        logprob_threshold=-1.0,
        no_speech_threshold=0.6,
        condition_on_previous_text=False,
        fp16=False if device == "cpu" else True  # Disable FP16 on CPU
    )

    text = result["text"].strip()

    # MINIMAL CLEANING - preserve context for better keyword extraction
    text = re.sub(r'\s+', ' ', text)  # Normalize whitespace
    text = re.sub(r'\[.*?\]', '', text)  # Remove bracketed content
    
    # Only remove extreme filler words (keep most content)
    text = re.sub(r'\b(um|uh)\b', '', text, flags=re.I)
    text = re.sub(r' +', ' ', text).strip()

    # Don't filter sentences too aggressively - keep shorter ones too
    sentences = [s.strip() for s in re.split(r'[.!?]+', text) if len(s.strip()) > 10]
    text = ". ".join(sentences)
    
    # Add proper sentence endings if missing
    if text and not text.endswith('.'):
        text += '.'

    # Return text without keywords (will be extracted in app.py with user-specified count)
    return text, []
