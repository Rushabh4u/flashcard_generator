# services/extract.py
from keybert import KeyBERT
import re
from typing import List

# Load once
kw_model = KeyBERT("sentence-transformers/all-MiniLM-L6-v2")

def _is_valid_keyword(keyword: str) -> bool:
    """Check if keyword is valid (not a sentence fragment or junk)."""
    kw = keyword.lower().strip()
    
    # Must have reasonable length
    if len(kw) < 3 or len(kw) > 50:
        return False
    
    # Reject if it's just numbers
    if kw.replace(' ', '').isdigit():
        return False
    
    # Reject generic/vague terms
    generic_terms = {
        'thing', 'things', 'stuff', 'way', 'ways', 'time', 'times', 
        'people', 'person', 'going', 'maybe', 'able', 'simple', 'main',
        'important', 'work', 'based', 'stated', 'naturally'
    }
    
    # Check if it's just a generic term
    words = kw.split()
    if len(words) == 1 and kw in generic_terms:
        return False
    
    # Reject if it contains too many generic words
    generic_count = sum(1 for w in words if w in generic_terms)
    if generic_count > len(words) / 2:
        return False
    
    # Reject sentence fragments (contains verbs in -ing form at start)
    if re.match(r'^(going|reading|learning|matching|exceeding|stating)', kw):
        return False
    
    # Reject if it looks like a sentence fragment (has question words)
    if any(kw.startswith(q) for q in ['what is', 'how does', 'why is', 'what are']):
        return False
    
    # Must not be all lowercase common words
    common_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for'}
    if all(w in common_words for w in words):
        return False
    
    return True

def _clean_keyword(keyword: str) -> str:
    """Clean and normalize keyword."""
    # Remove leading/trailing articles and prepositions
    kw = re.sub(r'^(the|a|an|of|in|on|at|to|for)\s+', '', keyword, flags=re.I)
    kw = re.sub(r'\s+(the|a|an|of|in|on|at|to|for)$', '', kw, flags=re.I)
    
    # Capitalize properly
    words = kw.split()
    if len(words) > 1:
        # Title case for multi-word phrases
        kw = ' '.join(w.capitalize() if w.lower() not in {'and', 'or', 'of', 'the'} else w.lower() for w in words)
    else:
        # Capitalize single words
        kw = kw.capitalize()
    
    return kw.strip()

def extract_educational_keywords(text: str, top_n: int = 10) -> List[str]:
    """Extract high-quality, meaningful keywords from text."""
    if not text or len(text.strip()) < 50:
        return ["Main Topic", "Key Concept"]
    
    # Minimal cleaning
    text = re.sub(r'\s+', ' ', text).strip()

    # Split into sentences
    sentences = [s.strip() for s in re.split(r'[.!?]', text) if len(s.strip()) > 20]
    
    if not sentences:
        sentences = [text]
    
    # Sample sentences if too many
    if len(sentences) > 100:
        step = max(1, len(sentences) // 100)
        sentences = sentences[::step][:100]

    try:
        # Extract with multiple strategies and combine results
        all_keywords = []
        
        # Strategy 1: Longer phrases (2-4 words) - more specific concepts
        candidates_long = kw_model.extract_keywords(
            " ".join(sentences),
            keyphrase_ngram_range=(2, 4),
            stop_words='english',
            use_mmr=True,
            diversity=0.8,
            top_n=top_n * 3
        )
        all_keywords.extend([item[0] for item in candidates_long] if candidates_long else [])
        
        # Strategy 2: Medium phrases (1-2 words) - core concepts
        candidates_medium = kw_model.extract_keywords(
            " ".join(sentences),
            keyphrase_ngram_range=(1, 2),
            stop_words='english',
            use_mmr=True,
            diversity=0.7,
            top_n=top_n * 2
        )
        all_keywords.extend([item[0] for item in candidates_medium] if candidates_medium else [])
        
        # Filter and clean keywords
        valid_keywords = []
        seen = set()
        
        for kw in all_keywords:
            kw_clean = _clean_keyword(kw)
            kw_lower = kw_clean.lower()
            
            # Check if valid and not duplicate
            if _is_valid_keyword(kw_clean) and kw_lower not in seen:
                seen.add(kw_lower)
                valid_keywords.append(kw_clean)
                
                if len(valid_keywords) >= top_n:
                    break
        
        # If we still don't have enough, try with less strict filtering
        if len(valid_keywords) < max(3, top_n // 2):
            print(f"⚠️ Only found {len(valid_keywords)} quality keywords, trying broader extraction...")
            candidates_broad = kw_model.extract_keywords(
                " ".join(sentences),
                keyphrase_ngram_range=(1, 3),
                stop_words='english',
                top_n=top_n * 2
            )
            
            for item in candidates_broad:
                kw_clean = _clean_keyword(item[0])
                kw_lower = kw_clean.lower()
                
                if kw_lower not in seen and len(kw_clean) >= 3:
                    seen.add(kw_lower)
                    valid_keywords.append(kw_clean)
                    
                    if len(valid_keywords) >= top_n:
                        break
        
        return valid_keywords[:top_n] if valid_keywords else ["Main Topic", "Key Concept", "Core Idea"]

    except Exception as e:
        print(f"KeyBERT failed: {e}")
        import traceback
        traceback.print_exc()
        return ["Main Topic", "Key Concept", "Core Idea"]