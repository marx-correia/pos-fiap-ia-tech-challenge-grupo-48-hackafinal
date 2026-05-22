from fastapi import FastAPI
from pathlib import Path
import json

app = FastAPI(title="FIAP Secure Systems - Report Service")

BASE = Path("/storage/reports")
BASE.mkdir(exist_ok=True)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/reports/{analysis_id}")
def get_report(analysis_id: str):

    report_file = BASE / f"{analysis_id}.json"

    if not report_file.exists():
        return {
            "status": "Em processamento"
        }

    with open(report_file) as f:
        return json.load(f)
