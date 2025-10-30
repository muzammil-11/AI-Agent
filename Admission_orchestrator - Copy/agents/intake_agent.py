import uuid
from typing import Dict, Any
from utils.db import upsert_applicant


def intake_node(state: Dict[str, Any]) -> Dict[str, Any]:
    app = state.get("applicant", {})
    if not app.get("applicant_id"):
        app["applicant_id"] = str(uuid.uuid4())
        upsert_applicant(app)

    state.setdefault("log", []).append(f"Intake complete for {app.get('name')} ({app['applicant_id']})")
    return state