from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
import os, json
from core.parser import parse_pdf
from scripts.insert import insert_student_entry

app = FastAPI()

@app.post("/parse-pdf/")
async def parse_pdf_endpoint(file: UploadFile = File(...)):
    result = parse_pdf(file.file)

    json_dir = "data"
    os.makedirs(json_dir, exist_ok=True)
    
    json_path = os.path.join(json_dir, "extracted.json")

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=4)

    return result

@app.post("/insert-data/")
async def insert_data(payload: dict):
    try:
        entry = insert_student_entry(payload)
        return {"status": "ok", "entry": entry}
    except Exception as e:
        return {"error": str(e)}
