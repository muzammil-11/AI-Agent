# =============================
from typing import Dict, Any


def demo_applicant_payload() -> Dict[str, Any]:
    return {
        "name": "Alex Johnson",
        "email": "alex.johnson@example.com",
        "program": "CS_MASTERS",
        "gpa": 3.4,
        "ielts": 7.0,
        "extras": {"prereqs": ["DSA", "Algorithms"]},
    }


def demo_documents_payload(applicant: Dict[str, Any]) -> Dict[str, str]:
    # Provide transcript text containing the applicant name and GPA to satisfy verification
    transcript_text = (
        f"Official Transcript for {applicant.get('name')}\n"
        f"GPA: {applicant.get('gpa')}\n"
        "Courses: DSA, Algorithms, Systems\n"
    )
    return {
        "transcript": transcript_text,
        "id_proof": "ID: Alex Johnson, Passport XXXX0000",
        "recommendation": "Recommendation letter for Alex Johnson from Prof. Smith",
    }