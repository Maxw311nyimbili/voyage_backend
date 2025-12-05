import requests
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image as RLImage, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from io import BytesIO
from datetime import datetime

# --- Apple-Inspired Color Palette ---
COLORS = {
    'primary': colors.HexColor('#1d1d1f'),      # Apple Gray (Almost Black)
    'secondary': colors.HexColor('#6e6e73'),    # Apple Gray (Medium)
    'accent': colors.HexColor('#ff9500'),       # Apple Orange
    'text': colors.HexColor('#1d1d1f'),         # Dark Text
    'text_light': colors.HexColor('#86868b'),   # Light Gray Text
    'bg_light': colors.HexColor('#f5f5f7'),     # Light Background
    'white': colors.HexColor('#ffffff'),
    'border': colors.HexColor('#d2d2d7')        # Border Gray
}

def get_image_for_pdf(url: str, width=4*inch, height=2.5*inch):
    """Download and prepare image for PDF with specific dimensions"""
    if not url:
        return None
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            img_data = BytesIO(response.content)
            img = RLImage(img_data, width=width, height=height)
            return img
    except Exception as e:
        print(f"Error downloading image for PDF: {e}")
    return None

def create_cover_page(canvas, doc):
    """Draws the minimalist cover page design"""
    canvas.saveState()
    
    # Clean white background
    canvas.setFillColor(COLORS['white'])
    canvas.rect(0, 0, 11*inch, 8.5*inch, fill=1)
    
    # Subtle accent circle (top right)
    canvas.setFillColor(COLORS['bg_light'])
    canvas.circle(10*inch, 7.5*inch, 2*inch, fill=1, stroke=0)
    
    # App Name
    canvas.setFont('Helvetica', 48)
    canvas.setFillColor(COLORS['primary'])
    canvas.drawCentredString(5.5*inch, 5.5*inch, "Voyage")
    
    # Subtitle
    canvas.setFont('Helvetica', 16)
    canvas.setFillColor(COLORS['accent'])
    canvas.drawCentredString(5.5*inch, 5*inch, "Your Personal Travel Companion")
    
    canvas.restoreState()

def header_footer(canvas, doc):
    """Draws minimal header and footer on subsequent pages"""
    canvas.saveState()
    
    # Top border line
    canvas.setStrokeColor(COLORS['border'])
    canvas.setLineWidth(0.5)
    canvas.line(0.75*inch, 7.75*inch, 10.25*inch, 7.75*inch)
    
    # Footer
    canvas.setFont('Helvetica', 9)
    canvas.setFillColor(COLORS['text_light'])
    canvas.drawString(0.75*inch, 0.5*inch, "Voyage")
    canvas.drawRightString(10.25*inch, 0.5*inch, f"Page {doc.page}")
    
    canvas.restoreState()

def generate_itinerary_pdf(itinerary_data: dict) -> BytesIO:
    """Generate a landscape PDF with Apple-inspired design"""
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, 
        pagesize=landscape(letter),
        rightMargin=0.75*inch, 
        leftMargin=0.75*inch,
        topMargin=1*inch, 
        bottomMargin=0.75*inch
    )
    
    elements = []
    styles = getSampleStyleSheet()
    
    # --- Custom Styles ---
    title_style = ParagraphStyle(
        'CoverTitle',
        parent=styles['Heading1'],
        fontSize=42,
        textColor=COLORS['primary'],
        alignment=TA_CENTER,
        spaceAfter=12,
        fontName='Helvetica',
        leading=48
    )
    
    subtitle_style = ParagraphStyle(
        'CoverSubtitle',
        parent=styles['Heading2'],
        fontSize=16,
        textColor=COLORS['secondary'],
        alignment=TA_CENTER,
        spaceAfter=40,
        fontName='Helvetica'
    )
    
    day_header_style = ParagraphStyle(
        'DayHeader',
        parent=styles['Heading2'],
        fontSize=20,
        textColor=COLORS['primary'],
        spaceAfter=16,
        spaceBefore=8,
        fontName='Helvetica'
    )
    
    activity_name_style = ParagraphStyle(
        'ActivityName',
        parent=styles['Heading3'],
        fontSize=13,
        textColor=COLORS['text'],
        spaceAfter=4,
        fontName='Helvetica-Bold'
    )
    
    activity_meta_style = ParagraphStyle(
        'ActivityMeta',
        parent=styles['BodyText'],
        fontSize=10,
        textColor=COLORS['accent'],
        spaceAfter=6,
        fontName='Helvetica'
    )
    
    activity_desc_style = ParagraphStyle(
        'ActivityDesc',
        parent=styles['BodyText'],
        fontSize=10,
        textColor=COLORS['secondary'],
        leading=14,
        fontName='Helvetica'
    )

    # --- Cover Page Content ---
    elements.append(Spacer(1, 2.5*inch))
    elements.append(Paragraph(itinerary_data.get('trip_title', 'Your Trip'), title_style))
    elements.append(Paragraph(f"Generated on {datetime.now().strftime('%B %d, %Y')}", subtitle_style))
    elements.append(PageBreak())

    # --- Itinerary Content ---
    for day_idx, day in enumerate(itinerary_data.get('days', [])):
        # Day Header
        day_title = f"Day {day.get('day')}: {day.get('title', '')}"
        elements.append(Paragraph(day_title, day_header_style))
        elements.append(Spacer(1, 0.15*inch))
        
        for activity in day.get('activities', []):
            # Layout: Image (Left) | Text (Right) in landscape
            img_url = activity.get('image_url')
            img = get_image_for_pdf(img_url, width=4*inch, height=2.5*inch) if img_url else None
            
            # Text Content
            text_content = []
            text_content.append(Paragraph(activity.get('time', ''), activity_meta_style))
            text_content.append(Paragraph(activity.get('name', ''), activity_name_style))
            text_content.append(Paragraph(activity.get('description', ''), activity_desc_style))
            
            if img:
                # 2-Column Table for landscape
                data = [[img, text_content]]
                col_widths = [4.2*inch, 5*inch]
                t = Table(data, colWidths=col_widths)
                t.setStyle(TableStyle([
                    ('VALIGN', (0,0), (-1,-1), 'TOP'),
                    ('LEFTPADDING', (0,0), (-1,-1), 0),
                    ('RIGHTPADDING', (0,0), (-1,-1), 12),
                    ('BOTTOMPADDING', (0,0), (-1,-1), 20),
                ]))
                elements.append(t)
            else:
                # Just Text
                for p in text_content:
                    elements.append(p)
                elements.append(Spacer(1, 0.25*inch))

        # Page break after each day for cleaner layout
        if day_idx < len(itinerary_data.get('days', [])) - 1:
            elements.append(PageBreak())

    # Build PDF with custom page templates
    doc.build(elements, onFirstPage=create_cover_page, onLaterPages=header_footer)
    
    buffer.seek(0)
    return buffer
