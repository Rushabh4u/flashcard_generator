import random
from typing import List, Dict

def generate_high_quality_quiz(flashcards: List[Dict], num_questions: int = 5) -> List[Dict]:
    """Generate high-quality multiple choice quiz focusing on important concepts."""
    
    if len(flashcards) < 3:
        return []
    
    # Prioritize flashcards with keywords (usually more important)
    prioritized_cards = sorted(flashcards, 
                             key=lambda x: 1 if x.get('keyword') else 0, 
                             reverse=True)
    
    # Select questions from prioritized cards
    selected_cards = prioritized_cards[:min(num_questions * 2, len(prioritized_cards))]
    selected_cards = random.sample(selected_cards, min(num_questions, len(selected_cards)))
    
    quiz = []
    
    for card in selected_cards:
        question = card['question']
        correct_answer = card['answer']
        
        # Skip if answer is too short or too long
        if len(correct_answer) < 20 or len(correct_answer) > 300:
            continue
        
        # Generate plausible wrong answers
        other_cards = [c for c in flashcards if c != card and len(c['answer']) > 20]
        
        if len(other_cards) < 2:
            continue
            
        wrong_answers = []
        attempts = 0
        
        while len(wrong_answers) < 3 and attempts < 20:
            wrong_card = random.choice(other_cards)
            wrong_answer = wrong_card['answer']
            
            # Ensure wrong answers are different enough
            if (wrong_answer != correct_answer and 
                len(wrong_answer) > 15 and
                wrong_answer not in wrong_answers):
                wrong_answers.append(wrong_answer)
            
            attempts += 1
        
        # If we couldn't get enough wrong answers, skip this question
        if len(wrong_answers) < 2:
            continue
        
        # Create options and shuffle
        options = [correct_answer] + wrong_answers[:3]
        random.shuffle(options)
        
        quiz.append({
            'question': question,
            'options': options,
            'correct_answer': correct_answer,
            'correct_index': options.index(correct_answer) + 1,
            'keyword': card.get('keyword', 'general')
        })
    
    return quiz[:num_questions]

# Keep the original function name for compatibility
def generate_quiz(flashcards: List[Dict], num_questions: int = 5) -> List[Dict]:
    return generate_high_quality_quiz(flashcards, num_questions)