# services/anki_export.py
import genanki

MODEL_ID = 1607392319
DECK_ID  = 2059384029

model = genanki.Model(
    MODEL_ID,
    'Lecture Flashcard',
    fields=[{'name': 'Question'}, {'name': 'Answer'}],
    templates=[{
        'name': 'Card 1',
        'qfmt': '<div style="font-size:22px">{{Question}}</div>',
        'afmt': '{{FrontSide}}<hr id="answer"><div style="font-size:18px">{{Answer}}</div>',
    }])

def export_to_anki(cards, path):
    deck = genanki.Deck(DECK_ID, "AI Lecture Flashcards")
    for c in cards:
        note = genanki.Note(model=model,
                            fields=[c['question'], c['answer'].replace('**','')])
        deck.add_note(note)
    genanki.Package(deck).write_to_file(path)