from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from typing import List, Dict
from datetime import datetime


def _clean_text_for_pdf(text: str) -> str:
    """Clean text to be safe for PDF generation, handling markdown."""
    if not text:
        return ""
    
    # Escape special XML/HTML characters
    text = text.replace('&', '&amp;')
    text = text.replace('<', '&lt;')
    text = text.replace('>', '&gt;')
    
    # Convert markdown bold to HTML bold
    import re
    text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)
    
    # Convert line breaks to <br/> tags
    text = text.replace('\n', '<br/>')
    
    return text

def generate_flashcards_pdf(cards: List[Dict], output_path: str, title: str = "Flashcards", accuracy: float = 0) -> str:
    """Generate a beautiful PDF with flashcards."""
    try:
        doc = SimpleDocTemplate(output_path, pagesize=letter,
                               rightMargin=0.75*inch, leftMargin=0.75*inch,
                               topMargin=0.75*inch, bottomMargin=0.75*inch)
        
        story = []
        styles = getSampleStyleSheet()
        
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a1a2e'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        
        question_style = ParagraphStyle(
            'Question',
            parent=styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#0f3460'),
            spaceAfter=10,
            fontName='Helvetica-Bold',
            leftIndent=10
        )
        
        answer_style = ParagraphStyle(
            'Answer',
            parent=styles['BodyText'],
            fontSize=11,
            textColor=colors.HexColor('#2d2d2d'),
            spaceAfter=20,
            leftIndent=20,
            rightIndent=10,
            leading=16
        )
        
        keyword_style = ParagraphStyle(
            'Keyword',
            parent=styles['Italic'],
            fontSize=9,
            textColor=colors.HexColor('#16213e'),
            spaceAfter=25,
            leftIndent=20
        )
        
        # Add title
        story.append(Paragraph(title, title_style))
        
        # Add generation date
        date_text = f"Generated on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}"
        if accuracy > 0:
            date_text += f" | Quality Score: {accuracy}%"
        
        story.append(Paragraph(date_text, 
                              ParagraphStyle('subtitle', parent=styles['Normal'], 
                                            fontSize=10, textColor=colors.grey, alignment=TA_CENTER)))
        story.append(Spacer(1, 0.3*inch))
        
        # Add flashcards
        for idx, card in enumerate(cards, 1):
            # Clean and format question
            question_text = _clean_text_for_pdf(card.get('question', 'No question'))
            q_text = f"<b>Q{idx}:</b> {question_text}"
            story.append(Paragraph(q_text, question_style))
            
            # Clean and format answer
            answer_text = _clean_text_for_pdf(card.get('answer', 'No answer'))
            a_text = f"<b>A:</b> {answer_text}"
            story.append(Paragraph(a_text, answer_style))
            
            # Add keyword if present
            if 'keyword' in card and card['keyword']:
                keyword_text = _clean_text_for_pdf(card['keyword'])
                kw_text = f"<i>Key Concept: {keyword_text}</i>"
                story.append(Paragraph(kw_text, keyword_style))
            
            # Add separator between cards
            if idx < len(cards):
                story.append(Spacer(1, 0.1*inch))
                line_table = Table([['']], colWidths=[6.5*inch])
                line_table.setStyle(TableStyle([
                    ('LINEBELOW', (0, 0), (-1, -1), 1, colors.HexColor('#e0e0e0')),
                ]))
                story.append(line_table)
                story.append(Spacer(1, 0.15*inch))
        
        # Build PDF
        doc.build(story)
        return output_path
        
    except Exception as e:
        print(f"PDF generation error: {e}")
        raise Exception(f"Failed to generate PDF: {str(e)}")