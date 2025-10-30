# =============================
import os
import datetime as dt
from typing import Dict, Optional


USE_REAL_GOOGLE = False  # flip to True after configuring credentials


def find_slot_and_book(applicant_name: str, applicant_email: str) -> Dict:
    if not USE_REAL_GOOGLE:
        # Simulate a slot tomorrow 10:00–10:30
        slot = (dt.datetime.now() + dt.timedelta(days=1)).replace(hour=10, minute=0, second=0, microsecond=0)
        return {"success": True, "slot": slot.isoformat(), "event_id": "SIM-123"}
    else:
        # TODO: implement Google Calendar API logic (list freebusy -> insert event)
        # Return dict in the same shape
        return {"success": False, "slot": None}