# =============================
import os
from typing import Dict, Any
from utils.offer_pdf import generate_offer_pdf
from utils.mailer import send_email_with_attachment


def offer_node(state: Dict[str, Any]) -> Dict[str, Any]:
    decision = state.get("decision", {}).get("status")
    app = state.get("applicant", {})

    if decision == "admit":
        pdf_path = generate_offer_pdf(app)
        send_email_with_attachment(
            to=app.get("email"),
            subject="Your Offer Letter",
            body=f"Dear {app.get('name')},\n\nCongratulations! Please find your admission offer attached.",
            attachment_path=pdf_path,
        )
        state["offer"] = {"sent": True, "path": pdf_path}
        state.setdefault("log", []).append(f"Offer letter sent: {pdf_path}")
    elif decision == "waitlist":
        send_email_with_attachment(
            to=app.get("email"),
            subject="Application Update",
            body=f"Dear {app.get('name')},\n\nYour application is currently on the waitlist. We will update you soon.",
            attachment_path=None,
        )
        state["offer"] = {"sent": True, "path": None}
        state.setdefault("log", []).append("Waitlist email sent")
    else:
        send_email_with_attachment(
            to=app.get("email"),
            subject="Application Decision",
            body=f"Dear {app.get('name')},\n\nWe appreciate your interest. At this time, we are unable to offer admission.",
            attachment_path=None,
        )
        state["offer"] = {"sent": True, "path": None}
        state.setdefault("log", []).append("Rejection email sent")

    return state