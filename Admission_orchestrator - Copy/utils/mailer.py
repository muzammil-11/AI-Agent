# =============================
import os
from typing import Optional


def send_email_with_attachment(to: str, subject: str, body: str, attachment_path: Optional[str] = None):
    # Prototype: print to console instead of sending
    print("\n--- EMAIL OUT ---")
    print("TO:", to)
    print("SUBJECT:", subject)
    print("BODY:\n", body)
    if attachment_path:
        print("ATTACHMENT:", attachment_path)
    print("--- END EMAIL ---\n")