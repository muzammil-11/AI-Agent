# =============================
from typing import Dict, Any, Optional
from utils.calendar import find_slot_and_book


def scheduler_node(state: Dict[str, Any]) -> Dict[str, Any]:
    app = state.get("applicant", {})

    # Prefer 30-min slots within next 14 days
    booking = find_slot_and_book(applicant_name=app.get("name"), applicant_email=app.get("email"))

    if booking.get("success"):
        state["interview"] = {"scheduled": True, "slot": booking.get("slot")}
        state.setdefault("log", []).append(f"Interview scheduled: {booking['slot']}")
    else:
        state["interview"] = {"scheduled": False, "slot": None}
        state.setdefault("log", []).append("No available interview slots (will route to decision)")

    return state