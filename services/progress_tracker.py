from datetime import datetime, timedelta
from typing import Dict, List


def generate_study_plan(num_flashcards: int) -> Dict:
    """Generate spaced repetition study schedule (NON-AI algorithm)."""
    
    today = datetime.now()
    
    # Spaced repetition intervals (scientifically proven)
    intervals = [1, 3, 7, 14, 30]
    
    schedule = {}
    
    for i in range(1, num_flashcards + 1):
        card_schedule = []
        for interval in intervals:
            review_date = (today + timedelta(days=interval)).strftime('%Y-%m-%d')
            card_schedule.append(review_date)
        
        schedule[f"Card {i}"] = card_schedule
    
    return schedule


def calculate_study_stats(num_cards: int) -> Dict:
    """Calculate study statistics (NON-AI)."""
    
    return {
        'total_cards': num_cards,
        'estimated_time': num_cards * 2,  # 2 minutes per card
        'reviews_needed': num_cards * 5,  # 5 reviews per card
        'mastery_days': 30  # Days to master all cards
    }