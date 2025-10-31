from flask import Flask, render_template, request, send_file
from werkzeug.utils import secure_filename
import os

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024
app.secret_key = 'your-secret-key-here'

# Make sure uploads directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

LATEST_DATA = {}

# ===== ACCURACY MEASUREMENT FUNCTION =====
# In app.py → replace calculate_flashcard_accuracy
def calculate_flashcard_accuracy(flashcards, transcript, keywords):
    if not flashcards:
        return 0, "None", []

    total = 0
    feedback = []
    for i, c in enumerate(flashcards, 1):
        score = 100
        issues = []

        q, a, kw = c['question'], c['answer'], c.get('keyword', '')

        if not q.endswith('?'): score -= 10; issues.append("no ?")
        if len(q.split()) < 4: score -= 15; issues.append("Q too short")
        if "**Definition**" not in a: score -= 25; issues.append("no def")
        if "**Example**" not in a and "**Context**" not in a: score -= 15; issues.append("no ex")
        if kw and kw.lower() not in q.lower() and kw.lower() not in a.lower():
            score -= 20; issues.append("keyword missing")

        feedback.append({"card": i, "score": score, "issues": issues or ["Perfect"]})
        total += score

    avg = total / len(flashcards)
    quality = "Excellent" if avg >= 90 else "Good" if avg >= 75 else "Fair"
    return round(avg, 1), quality, feedback

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/process', methods=['POST'])
def process():
    try:
        # Check if file or YouTube URL was provided
        if 'video_file' in request.files and request.files['video_file'].filename:
            video_file = request.files['video_file']
            if video_file.filename == '':
                return render_template('index.html', error='Please select a file')

            filename = secure_filename(video_file.filename)
            temp_audio_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            video_file.save(temp_audio_path)

        elif request.form.get('youtube_url'):
            youtube_url = request.form.get('youtube_url')
            if not youtube_url:
                return render_template('index.html', error='Please provide a YouTube URL')

            from utils.youtube import download_audio
            temp_audio_path = download_audio(youtube_url, app.config['UPLOAD_FOLDER'])

        else:
            return render_template('index.html', error='Please provide a file or YouTube URL')

        # Import services
        from services.transcribe import transcribe_audio
        from services.extract import extract_educational_keywords as extract_keywords
        from services.flashcards import generate_flashcards
        from services.summarizer import generate_summary
        from services.quiz_generator import generate_quiz
        from services.progress_tracker import generate_study_plan, calculate_study_stats

        # ===== PROCESS AUDIO =====
        transcript_text, keywords = transcribe_audio(temp_audio_path)

        # Safety: avoid empty transcript
        if not transcript_text or len(transcript_text.strip()) == 0:
            return render_template('index.html', error="Transcription failed — no audio content detected.")

        # Get user-specified keyword count (default 25)
        top_n = int(request.form.get('top_n', 25))
        keywords = extract_keywords(transcript_text, top_n=top_n)

        # Safety: fallback keywords
        if not keywords or len(keywords) == 0:
            keywords = ["Introduction", "Concept", "Definition", "Topic"]
            print("⚠️ No keywords found — using fallback keywords.")

        import gc
        gc.collect()

        # Generate flashcards safely with full transcript
        flashcards = generate_flashcards(transcript_text, keywords)

        if not flashcards or len(flashcards) == 0:
            flashcards = [{
                "question": "What is the main topic discussed in the lecture?",
                "answer": "The lecture discusses important learning concepts related to the topic.",
                "keyword": "Topic"
            }]
            print("⚠️ No flashcards generated — using fallback card.")

        # ===== ACCURACY MEASUREMENT =====
        accuracy, quality, card_feedback = calculate_flashcard_accuracy(
            flashcards, transcript_text, keywords
        )

        # Generate summary safely
        if len(transcript_text.strip()) < 50:
            summary = "Summary not available — insufficient transcript data."
        else:
            summary = generate_summary(transcript_text)

        # Generate other data
        quiz = generate_quiz(flashcards, num_questions=4)
        study_plan = generate_study_plan(len(flashcards))
        stats = calculate_study_stats(len(flashcards))

        # Store data
        LATEST_DATA.update({
            'flashcards': flashcards,
            'transcript': transcript_text,
            'keywords': keywords,
            'summary': summary,
            'quiz': quiz,
            'study_plan': study_plan,
            'stats': stats,
            'accuracy': accuracy,
            'quality': quality,
            'card_feedback': card_feedback
        })

        # Render results
        return render_template(
            'results.html',
            transcript=transcript_text,
            keywords=keywords,
            cards=flashcards,
            summary=summary,
            stats=stats,
            accuracy=accuracy,
            quality=quality,
            card_feedback=card_feedback
        )

    except Exception as e:
        import traceback
        print(f"Error: {str(e)}")
        print(traceback.format_exc())
        return render_template('index.html', error=f'Processing failed: {str(e)}')


@app.route('/download.pdf')
def download_pdf():
    try:
        from services.pdf_export import generate_flashcards_pdf
        from datetime import datetime

        cards = LATEST_DATA.get('flashcards', [])
        pdf_filename = f"flashcards_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        pdf_path = os.path.join(app.config['UPLOAD_FOLDER'], pdf_filename)

        accuracy = LATEST_DATA.get('accuracy', 0)
        generate_flashcards_pdf(cards, pdf_path, title="AI Generated Flashcards", accuracy=accuracy)
        return send_file(pdf_path, as_attachment=True, download_name=pdf_filename)
    except Exception as e:
        import traceback
        traceback.print_exc()
        return render_template('index.html', error='Failed to generate or send PDF. Server error: ' + str(e))


@app.route('/quiz')
def quiz_page():
    quiz = LATEST_DATA.get('quiz', [])
    return render_template('quiz.html', quiz=quiz)


@app.route('/debug_accuracy')
def debug_accuracy():
    flashcards = LATEST_DATA.get('flashcards', [])
    transcript = LATEST_DATA.get('transcript', '')
    keywords = LATEST_DATA.get('keywords', [])

    if not flashcards:
        return "No flashcards available for accuracy measurement"

    accuracy, quality, card_feedback = calculate_flashcard_accuracy(flashcards, transcript, keywords)

    result = f"""
    <h2>Flashcard Accuracy Analysis</h2>
    <p><strong>Overall Accuracy:</strong> {accuracy:.1f}%</p>
    <p><strong>Quality Rating:</strong> {quality}</p>
    <h3>Individual Card Analysis:</h3>
    """

    for feedback in card_feedback:
        result += f"""
        <div style="border: 1px solid #ccc; margin: 10px; padding: 10px;">
            <p><strong>Card {feedback['card_number']}:</strong> {feedback['score']:.1f}%</p>
            <p><strong>Question:</strong> {feedback['question']}</p>
            <p><strong>Feedback:</strong> {', '.join(feedback['feedback']) if feedback['feedback'] else 'Good quality!'}</p>
        </div>
        """

    return result


# ===========================
# AUTO OPEN BROWSER SECTION
# ===========================
if __name__ == '__main__':
    import webbrowser
    import threading

    def open_browser():
        webbrowser.open_new("http://127.0.0.1:5000/")

    # Start Flask and open browser automatically
    threading.Timer(1, open_browser).start()
    app.run(debug=True, port=5000)
