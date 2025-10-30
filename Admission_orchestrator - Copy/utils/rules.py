# =============================
from typing import Dict, Tuple, List, Any


PROGRAM_RULES: Dict[str, Dict[str, Any]] = {
    "GENERAL": {"min_gpa": 2.5, "min_ielts": 5.5},
    "CS_MASTERS": {"min_gpa": 3.0, "min_ielts": 6.5, "prereqs": ["DSA", "Algorithms"]},
    "MBA": {"min_gpa": 2.8, "min_ielts": 6.0},
}


def check_rules(applicant: Dict[str, Any], rules: Dict[str, Any]) -> Tuple[bool, List[str]]:
    reasons: List[str] = []
    passed = True

    gpa = float(applicant.get("gpa") or 0.0)
    ielts = float(applicant.get("ielts") or 0.0)

    if gpa < rules.get("min_gpa", 0):
        passed = False
        reasons.append(f"GPA {gpa} < min {rules.get('min_gpa')}")

    if ielts < rules.get("min_ielts", 0):
        passed = False
        reasons.append(f"IELTS {ielts} < min {rules.get('min_ielts')}")

    # Simple prereq check via declared extras
    prereqs = rules.get("prereqs", [])
    extras = applicant.get("extras", {}) if isinstance(applicant.get("extras"), dict) else {}
    completed = set(map(str.lower, extras.get("prereqs", [])))
    for req in prereqs:
        if req.lower() not in completed:
            passed = False
            reasons.append(f"Missing prerequisite: {req}")

    if passed:
        reasons.append("Meets minimum program requirements")

    return passed, reasons