import os
from typing import Any, Dict
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi import UploadFile, File, Form, HTTPException
from pydantic import BaseModel

from workflow.admission_graph import build_graph, AdmissionState
from utils.db import init_db, upsert_applicant, get_applicant_by_email
from utils.demo_data import demo_applicant_payload, demo_documents_payload
from utils.ocr import extract_text_from_docs

load_dotenv()


class OrchestrateRequest(BaseModel):
    applicant: Dict[str, Any]
    documents: Dict[str, Any]


app = FastAPI(title="Admission Orchestrator")
GRAPH = None


@app.on_event("startup")
def on_startup():
    global GRAPH
    init_db()
    GRAPH = build_graph()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/orchestrate")
def orchestrate(req: OrchestrateRequest):
    start_state: AdmissionState = {
        "applicant": req.applicant,
        "documents": req.documents,
        "verification": {"status": "pending", "issues": []},
        "eligibility": {"status": "unknown", "reasons": []},
        "interview": {"scheduled": False, "slot": None},
        "decision": {"status": "pending", "notes": []},
        "offer": {"sent": False, "path": None},
        "log": [],
    }

    final_state = GRAPH.invoke(start_state)
    return final_state


class IntakeRequest(BaseModel):
    name: str
    email: str
    program: str = "GENERAL"
    gpa: float = 0.0
    ielts: float = 0.0
    extras: Dict[str, Any] | None = None


@app.post("/intake")
def intake(req: IntakeRequest):
    applicant = {
        "name": req.name,
        "email": req.email,
        "program": req.program,
        "gpa": req.gpa,
        "ielts": req.ielts,
        "extras": req.extras or {},
    }
    # Reuse graph intake path to set applicant_id and upsert
    state: AdmissionState = {"applicant": applicant}
    from agents.intake_agent import intake_node
    out = intake_node(state)
    return {"applicant": out["applicant"]}


@app.post("/verify-upload")
async def verify_upload(
    email: str = Form(...),
    transcript: UploadFile | None = File(None),
    id_proof: UploadFile | None = File(None),
    recommendation: UploadFile | None = File(None),
):
    app_row = get_applicant_by_email(email)
    if not app_row:
        raise HTTPException(status_code=404, detail="Applicant not found. Complete intake first.")

    docs: Dict[str, Any] = {}
    uploads = {"transcript": transcript, "id_proof": id_proof, "recommendation": recommendation}
    for key, f in uploads.items():
        if f is None:
            continue
        content = await f.read()
        temp_dir = os.path.join("generated", "uploads")
        os.makedirs(temp_dir, exist_ok=True)
        temp_path = os.path.join(temp_dir, f.filename)
        with open(temp_path, "wb") as out:
            out.write(content)
        docs[key] = temp_path

    text_docs = extract_text_from_docs(docs)

    # Run only verify -> eligibility path using the graph
    start_state: AdmissionState = {
        "applicant": app_row,
        "documents": text_docs,
        "verification": {"status": "pending", "issues": []},
        "eligibility": {"status": "unknown", "reasons": []},
        "log": [],
    }

    final_state = GRAPH.invoke(start_state)
    return {
        "verification": final_state.get("verification"),
        "eligibility": final_state.get("eligibility"),
        "log": final_state.get("log", []),
    }

@app.get("/demo")
def demo():
    applicant = demo_applicant_payload()
    start_state: AdmissionState = {
        "applicant": applicant,
        "documents": demo_documents_payload(applicant),
        "verification": {"status": "pending", "issues": []},
        "eligibility": {"status": "unknown", "reasons": []},
        "interview": {"scheduled": False, "slot": None},
        "decision": {"status": "pending", "notes": []},
        "offer": {"sent": False, "path": None},
        "log": [],
    }
    final_state = GRAPH.invoke(start_state)
    return final_state


@app.post("/orchestrate-upload")
async def orchestrate_upload(
    name: str = Form(...),
    email: str = Form(...),
    program: str = Form("GENERAL"),
    gpa: float = Form(0.0),
    ielts: float = Form(0.0),
    prereqs: str = Form(""),
    transcript: UploadFile | None = File(None),
    id_proof: UploadFile | None = File(None),
    recommendation: UploadFile | None = File(None),
):
    # Read uploaded files into memory and OCR them via utility
    docs: Dict[str, Any] = {}
    uploads = {"transcript": transcript, "id_proof": id_proof, "recommendation": recommendation}
    for key, f in uploads.items():
        if f is None:
            continue
        content = await f.read()
        # Write to a temp file to leverage existing OCR code paths if needed
        temp_dir = os.path.join("generated", "uploads")
        os.makedirs(temp_dir, exist_ok=True)
        temp_path = os.path.join(temp_dir, f.filename)
        with open(temp_path, "wb") as out:
            out.write(content)
        docs[key] = temp_path

    # OCR or passthrough
    text_docs = extract_text_from_docs(docs)

    start_state: AdmissionState = {
        "applicant": {
            "name": name,
            "email": email,
            "program": program,
            "gpa": gpa,
            "ielts": ielts,
            "extras": {"prereqs": [s.strip() for s in prereqs.split(",") if s.strip()]},
        },
        "documents": text_docs,
        "verification": {"status": "pending", "issues": []},
        "eligibility": {"status": "unknown", "reasons": []},
        "interview": {"scheduled": False, "slot": None},
        "decision": {"status": "pending", "notes": []},
        "offer": {"sent": False, "path": None},
        "log": [],
    }

    final_state = GRAPH.invoke(start_state)
    return final_state


static_dir = os.path.join(os.path.dirname(__file__), "frontend")
if os.path.isdir(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")


@app.get("/")
def root():
    index_path = os.path.join(static_dir, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "Frontend not found. Use /demo or POST /orchestrate."}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app:app", host="0.0.0.0", port=int(os.getenv("PORT", "8000")), reload=True)