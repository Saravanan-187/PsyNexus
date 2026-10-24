"""
Path: c:/Users/Saravanan/Downloads/PsyNexus/backend/services/report_generator.py
Purpose: Generates a professional PDF report containing the comprehensive results of the 
multimodal mental health assessment using the ReportLab library.
"""
import os
import uuid
import datetime
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors

def get_recommendations(risk_level):
    """Provides clinical-style recommendations based on the risk level."""
    if risk_level == "Low":
        return "Maintain your current healthy routines. Practice mindfulness, ensure adequate sleep, and continue engaging in positive social interactions. No immediate psychological intervention is required."
    elif risk_level == "Moderate":
        return "Consider speaking to a counselor or therapist to address emerging stressors. Practice guided meditation, increase physical activity, and monitor your emotional state closely over the next few weeks."
    else:
        return "We strongly recommend scheduling an appointment with a licensed mental health professional immediately. Please reach out to trusted family members, a therapist, or a national support helpline for immediate assistance."

def generate_assessment_pdf(assessment_data, user_data, reports_folder):
    """
    Generates the PDF report and saves it to the reports directory.
    
    Args:
        assessment_data (dict): Contains final_score, transcript, risk_level, explanation, and breakdown.
        user_data (dict): Contains the user's name and email.
        reports_folder (str): Absolute path to the backend/reports directory.
        
    Returns:
        dict: A dictionary containing the status and the absolute path to the generated PDF.
    """
    try:
        # Ensure the reports folder exists
        os.makedirs(reports_folder, exist_ok=True)
        
        # Generate a unique, safe filename
        safe_name = user_data.get('name', 'user').replace(' ', '_').lower()
        filename = f"psynexus_report_{safe_name}_{uuid.uuid4().hex[:8]}.pdf"
        filepath = os.path.join(reports_folder, filename)
        
        # Initialize the PDF document
        doc = SimpleDocTemplate(filepath, pagesize=letter, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=18)
        styles = getSampleStyleSheet()
        
        # Extract custom styles
        title_style = styles['Heading1']
        title_style.alignment = 1  # Center alignment
        subtitle_style = styles['Heading2']
        subtitle_style.textColor = colors.darkblue
        normal_style = styles['Normal']
        
        # This list holds the sequential elements to be drawn on the PDF
        elements = []
        
        # --- TITLE ---
        elements.append(Paragraph("PsyNexus Mental Wellness Report", title_style))
        elements.append(Spacer(1, 20))
        
        # --- USER DETAILS ---
        elements.append(Paragraph("Patient Information", subtitle_style))
        user_info = [
            ["Name:", user_data.get('name', 'N/A')],
            ["Email:", user_data.get('email', 'N/A')],
            ["Date:", datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")]
        ]
        t1 = Table(user_info, colWidths=[100, 300])
        t1.setStyle(TableStyle([
            ('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0,0), (-1,-1), 6)
        ]))
        elements.append(t1)
        elements.append(Spacer(1, 20))
        
        # --- ASSESSMENT RESULTS ---
        elements.append(Paragraph("Assessment Results", subtitle_style))
        risk_level = assessment_data.get('risk_level', 'Unknown')
        
        # Dynamically color-code the risk text
        risk_color = "green" if risk_level == "Low" else ("orange" if risk_level == "Moderate" else "red")
        
        score_text = f"<b>Final Risk Score:</b> {assessment_data.get('final_score', 0)}/100"
        level_text = f"<b>Risk Level:</b> <font color='{risk_color}'>{risk_level}</font>"
        
        elements.append(Paragraph(score_text, normal_style))
        elements.append(Spacer(1, 5))
        elements.append(Paragraph(level_text, normal_style))
        elements.append(Spacer(1, 10))
        
        elements.append(Paragraph("<b>Explanation:</b> " + assessment_data.get('explanation', ''), normal_style))
        elements.append(Spacer(1, 20))
        
        # --- MULTIMODAL BREAKDOWN TABLE ---
        elements.append(Paragraph("Multimodal Analysis Breakdown", subtitle_style))
        breakdown = assessment_data.get('modality_breakdown', {})
        
        data = [
            ["Modality analyzed", "Score Contribution (Risk factor)"],
            ["Spoken Text (Sentiment)", f"{breakdown.get('text_contribution', 'N/A')}"],
            ["Facial Emotion", f"{breakdown.get('emotion_contribution', 'N/A')}"],
            ["Voice Acoustics", f"{breakdown.get('voice_contribution', 'N/A')}"]
        ]
        
        t2 = Table(data, colWidths=[200, 200])
        t2.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#2b2b2b")),
            ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0,0), (-1,0), 12),
            ('BACKGROUND', (0,1), (-1,-1), colors.HexColor("#f3f4f6")),
            ('GRID', (0,0), (-1,-1), 1, colors.black)
        ]))
        elements.append(t2)
        elements.append(Spacer(1, 20))
        
        # --- TRANSCRIPT ---
        elements.append(Paragraph("Audio Transcript", subtitle_style))
        elements.append(Paragraph(assessment_data.get('transcript', 'No transcript provided.'), normal_style))
        elements.append(Spacer(1, 20))
        
        # --- RECOMMENDATIONS ---
        elements.append(Paragraph("Recommendations", subtitle_style))
        elements.append(Paragraph(get_recommendations(risk_level), normal_style))
        
        # Compile and build the PDF
        doc.build(elements)
        
        return {"status": True, "file_path": filepath}
        
    except Exception as e:
        return {"status": False, "error": str(e)}
