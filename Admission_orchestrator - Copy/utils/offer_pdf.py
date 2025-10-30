# =============================
import os
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from datetime import datetime
from dotenv import load_dotenv
load_dotenv()

INSTITUTION_NAME = os.getenv("INSTITUTION_NAME", "Sample University")


def generate_offer_pdf(applicant: dict) -> str:
    os.makedirs("generated", exist_ok=True)
    filename = f"generated/offer_{applicant.get('applicant_id','unknown')}.pdf"
    c = canvas.Canvas(filename, pagesize=A4)
    width, height = A4

    c.setFont("Helvetica-Bold", 20)
    c.drawString(72, height - 72, f"{INSTITUTION_NAME} – Offer of Admission")

    c.setFont("Helvetica", 12)
    y = height - 120
    lines = [
        f"Date: {datetime.now().strftime('%Y-%m-%d')}",
        f"Applicant: {applicant.get('name')}",
        f"Program: {applicant.get('program')}",
        "",
        "Congratulations! We are pleased to offer you admission.",
        "Please confirm your acceptance by the stated deadline.",
    ]
    for line in lines:
        c.drawString(72, y, line)
        y -= 20

    c.showPage()
    c.save()
    return filename