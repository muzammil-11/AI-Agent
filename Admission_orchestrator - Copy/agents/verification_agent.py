from typing import Dict, Any, List
from utils.ocr import extract_text_from_docs
from utils.db import get_applicant_by_id
from utils.text import fuzzy_equal


REQUIRED_DOCS = ["transcript", "id_proof", "recommendation"]


def verification_node(state: Dict[str, Any]) -> Dict[str, Any]:
    app = state.get("applicant", {})
    docs = state.get("documents", {})

    issues: List[str] = []
    missing = [d for d in REQUIRED_DOCS if d not in docs]
    if missing:
        issues.append(f"Missing documents: {', '.join(missing)}")

    # OCR & consistency checks (simulate if no files)
    extracted = extract_text_from_docs(docs)

    # Compare name presence in transcript text (containment check)
    transcript_text = extracted.get("transcript", "")
    if app.get("name") and transcript_text:
        if app["name"].lower() not in transcript_text.lower():
            issues.append("Name mismatch between application and transcript")

    # GPA presence (very loose heuristic demo)
    if app.get("gpa") is not None and transcript_text:
        if str(app["gpa"]) not in transcript_text:
            # Not necessarily an error; transcripts vary
            issues.append("GPA not clearly found in transcript (manual review)")

    status = "verified" if not issues else "needs_review"
    state["verification"] = {"status": status, "issues": issues}
    state.setdefault("log", []).append(f"Verification status: {status} | Issues: {issues}")
    return state