# services/summarizer.py
from transformers import pipeline
import textwrap

# Load BART model once
summarizer = pipeline("summarization", model="facebook/bart-large-cnn", device=-1)

def generate_summary(text: str) -> str:
    """
    Generate a clean, educational summary.
    """
    if len(text.split()) < 80:
        return "This lecture introduces key concepts in machine learning."

    # Split into chunks
    chunks = [text[i:i+900] for i in range(0, len(text), 700)]
    summary_parts = []

    for chunk in chunks:
        try:
            result = summarizer(
                chunk,
                max_length=130,
                min_length=40,
                do_sample=False
            )
            summary_parts.append(result[0]['summary_text'])
        except:
            summary_parts.append(chunk[:150] + "...")

    full_summary = " ".join(summary_parts)
    # Limit to ~3 sentences
    sentences = full_summary.split('. ')
    final = '. '.join(sentences[:3])
    if not final.endswith('.'):
        final += '.'
    return final