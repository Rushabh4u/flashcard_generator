# services/flashcards.py
import re
from typing import List, Dict, Tuple

try:
    from sentence_transformers import SentenceTransformer, util
    import torch
    s_model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
    SEMANTIC_AVAILABLE = True
except Exception:
    SEMANTIC_AVAILABLE = False
    print("⚠️ Semantic search not available - using keyword matching")

def _split_into_sentences(text: str) -> List[str]:
    """Split text into sentences with better handling."""
    sentences = re.split(r'(?<=[.!?])\s+', text)
    return [s.strip() for s in sentences if len(s.strip()) > 15]

def _find_relevant_context(transcript: str, keyword: str, num_sentences: int = 3) -> List[str]:
    """Find the most relevant sentences for a keyword using semantic similarity or keyword matching."""
    sentences = _split_into_sentences(transcript)
    if not sentences:
        return []
    
    # Try semantic search first
    if SEMANTIC_AVAILABLE:
        try:
            sent_embeddings = s_model.encode(sentences, convert_to_tensor=True)
            query_emb = s_model.encode(keyword, convert_to_tensor=True)
            cos_scores = util.cos_sim(query_emb, sent_embeddings)[0]
            
            # Get top N sentences
            top_indices = cos_scores.argsort(descending=True)[:num_sentences * 2]
            relevant = []
            for idx in top_indices:
                idx = int(idx.cpu().numpy())
                score = float(cos_scores[idx])
                if score > 0.25:  # Relevance threshold
                    relevant.append(sentences[idx])
                if len(relevant) >= num_sentences:
                    break
            return relevant
        except Exception as e:
            print(f"Semantic search failed: {e}")
    
    # Fallback to keyword matching
    relevant = []
    kw_lower = keyword.lower()
    for sent in sentences:
        if kw_lower in sent.lower():
            relevant.append(sent)
            if len(relevant) >= num_sentences:
                break
    return relevant

# Old helper functions removed - replaced by _extract_comprehensive_info

def _generate_question(keyword: str, context_sentences: List[str]) -> str:
    """Generate a meaningful question based on keyword and context."""
    if not context_sentences:
        return f"What is {keyword}?"
    
    # Check context for question type hints
    context_text = " ".join(context_sentences).lower()
    kw_lower = keyword.lower()
    
    # More specific question patterns based on context
    if any(word in context_text for word in ['algorithm', 'method', 'technique', 'approach']):
        return f"Explain the {keyword} algorithm/method."
    elif any(word in context_text for word in ['process', 'work', 'function', 'operate', 'mechanism', 'procedure']):
        return f"How does {keyword} work?"
    elif any(word in context_text for word in ['difference', 'distinguish', 'compare', 'versus', 'vs', 'contrast']):
        return f"What distinguishes {keyword} from other approaches?"
    elif any(word in context_text for word in ['type', 'kind', 'category', 'classification', 'varieties']):
        return f"What are the different types of {keyword}?"
    elif any(word in context_text for word in ['advantage', 'benefit', 'useful', 'help', 'improve']):
        return f"What are the advantages of {keyword}?"
    elif any(word in context_text for word in ['application', 'used', 'apply', 'use case', 'example']):
        return f"What are the applications of {keyword}?"
    elif any(word in context_text for word in ['define', 'definition', 'means', 'refers to', 'is a']):
        return f"Define {keyword}."
    elif any(word in context_text for word in ['why', 'reason', 'because', 'purpose', 'goal']):
        return f"Why is {keyword} important?"
    elif any(word in context_text for word in ['component', 'part', 'element', 'consist']):
        return f"What are the key components of {keyword}?"
    else:
        # Default to "What is" for concepts
        return f"What is {keyword}?"

def _extract_comprehensive_info(sentences: List[str], keyword: str) -> Tuple[str, str, str]:
    """Extract definition, explanation, and examples from sentences."""
    kw_lower = keyword.lower()
    
    definition = ""
    explanation = ""
    examples = []
    
    # Patterns for different types of information
    definition_patterns = [
        (r'\b(is|are)\s+(a|an|the)?\s*([^.!?]{10,100})', 'definition'),
        (r'\b(means|refers to|defined as|known as)\s+([^.!?]{10,100})', 'definition'),
        (r'\b(can be described as|describes?)\s+([^.!?]{10,100})', 'definition'),
    ]
    
    example_patterns = [
        r'\b(for example|for instance|such as|like|e\.g\.|including)\b',
        r'\b(consider|suppose|imagine|let\'s say)\b',
        r'\b(one example|another example|examples include)\b'
    ]
    
    explanation_patterns = [
        r'\b(because|since|as|due to|this is why)\b',
        r'\b(works by|functions by|operates by)\b',
        r'\b(allows|enables|helps|provides)\b'
    ]
    
    for sent in sentences:
        sent_lower = sent.lower()
        
        # Look for definition
        if not definition and kw_lower in sent_lower:
            for pattern, ptype in definition_patterns:
                match = re.search(pattern, sent, re.I)
                if match:
                    definition = sent
                    break
        
        # Look for examples
        if kw_lower in sent_lower or not examples:
            for pattern in example_patterns:
                if re.search(pattern, sent, re.I):
                    examples.append(sent)
                    break
        
        # Look for explanation
        if not explanation and kw_lower in sent_lower:
            for pattern in explanation_patterns:
                if re.search(pattern, sent, re.I):
                    explanation = sent
                    break
    
    return definition, explanation, examples

def _build_comprehensive_answer(keyword: str, context_sentences: List[str]) -> str:
    """Build a detailed, comprehensive answer with proper structure."""
    if not context_sentences:
        return f"{keyword} is discussed in the video content. Please refer to the transcript for details."
    
    # Extract structured information
    definition, explanation, examples = _extract_comprehensive_info(context_sentences, keyword)
    
    # Build answer parts
    answer_parts = []
    
    # 1. Main definition/description (always include)
    if definition:
        # Clean up the definition
        clean_def = definition.strip()
        answer_parts.append(clean_def)
    else:
        # Use first relevant sentence as description
        main_desc = context_sentences[0].strip()
        answer_parts.append(main_desc)
    
    # 2. Additional explanation (if different from definition)
    if explanation and explanation != definition:
        answer_parts.append(f"\n{explanation.strip()}")
    elif len(context_sentences) > 1 and context_sentences[1] != definition:
        # Use second sentence as additional context
        answer_parts.append(f"\n{context_sentences[1].strip()}")
    
    # 3. Examples (formatted nicely)
    if examples:
        example_text = examples[0].strip()
        answer_parts.append(f"\n\n**Example:** {example_text}")
    
    # 4. Additional context (if we have more information)
    remaining = [s for s in context_sentences if s not in [definition, explanation] + examples]
    if remaining and len(answer_parts) < 3:
        # Add one more sentence for completeness
        answer_parts.append(f"\n{remaining[0].strip()}")
    
    # Combine all parts
    full_answer = "".join(answer_parts)
    
    # Ensure minimum length and quality
    if len(full_answer) < 100:
        # Add more context if answer is too short
        additional = " ".join(context_sentences[:3])
        full_answer = additional
    
    return full_answer.strip()

def generate_flashcards(transcript: str, keywords: List[str], max_cards: int = 15) -> List[Dict]:
    """Generate comprehensive, detailed flashcards from transcript and keywords."""
    if not transcript or not keywords:
        return [{
            "question": "What is the main topic of this video?",
            "answer": "Please review the video content for details about the main concepts discussed.",
            "keyword": "Main Topic"
        }]
    
    cards = []
    seen = set()
    
    print(f"\n📝 Generating flashcards for {len(keywords)} keywords...")
    
    for idx, kw in enumerate(keywords, 1):
        kw = str(kw).strip()
        if not kw or kw.lower() in seen or len(cards) >= max_cards:
            continue
        seen.add(kw.lower())
        
        print(f"  Processing {idx}/{len(keywords)}: {kw}")
        
        # Find MORE relevant context (8-10 sentences for comprehensive answers)
        context_sentences = _find_relevant_context(transcript, kw, num_sentences=10)
        
        if not context_sentences or len(context_sentences) < 2:
            print(f"    ⚠️ Insufficient context for {kw}, skipping...")
            continue
        
        # Generate question
        question = _generate_question(kw, context_sentences)
        
        # Build comprehensive answer
        answer = _build_comprehensive_answer(kw, context_sentences)
        
        # Quality check: ensure answer is substantial
        if len(answer) < 50:
            print(f"    ⚠️ Answer too short for {kw}, skipping...")
            continue
        
        cards.append({
            "question": question,
            "answer": answer,
            "keyword": kw
        })
        
        print(f"    ✅ Generated card: {len(answer)} chars")
    
    print(f"\n✅ Generated {len(cards)} high-quality flashcards\n")
    
    return cards if cards else [{
        "question": "What is the main topic of this video?",
        "answer": "The video discusses various concepts. Please review the full transcript for specific details about the topics covered.",
        "keyword": "Main Topic"
    }]