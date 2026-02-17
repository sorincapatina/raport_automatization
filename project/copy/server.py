from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
import pdfplumber
import re
import json
import os

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==== Funcții de parsare (versiunea robustă ta) ====

def extract_lab_info(text):
    info = {"numar": None, "tema": None, "scop": None}
    
    patterns_num = [
        r"laborator\s*nr\.?\s*(\d+)",
        r"nr\.?\s*(\d+)",
        r"lab\s*(\d+)",
        r"lucrarea\s*(\d+)",
        r"LUCRARE DE LABORATOR NR\.?\s*(\d+)"
    ]
    for pattern in patterns_num:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            info["numar"] = match.group(1)
            break
    
    patterns_tema = [
        r"tema\s*:?\s*(.+?)(?=\n\s*\n|\n\s*[A-ZĂȘȚÎ]|$)",
        r"subiect\s*:?\s*(.+?)(?=\n\s*\n|\n\s*[A-ZĂȘȚÎ]|$)",
        r"tema lucrării\s*:?\s*(.+?)(?=\n\s*\n|\n\s*[A-ZĂȘȚÎ]|$)"
    ]
    for pattern in patterns_tema:
        match = re.search(pattern, text, flags=re.IGNORECASE | re.DOTALL)
        if match:
            tema = match.group(1).strip()
            tema = re.sub(r'\s+', ' ', tema)
            info["tema"] = tema
            break
    
    patterns_scop = [
        r"scopul lucrării\s*:?\s*(.+?)(?=\n\s*\n|\n\s*[A-ZĂȘȚÎ]{2,}|\n\s*[1-9]\.|$)",
        r"obiective\s*:?\s*(.+?)(?=\n\s*\n|\n\s*[A-ZĂȘȚÎ]{2,}|\n\s*[1-9]\.|$)",
        r"scop\s*:?\s*(.+?)(?=\n\s*\n|\n\s*[A-ZĂȘȚÎ]{2,}|\n\s*[1-9]\.|$)"
    ]
    for pattern in patterns_scop:
        match = re.search(pattern, text, flags=re.IGNORECASE | re.DOTALL)
        if match:
            scop = match.group(1).strip()
            scop = re.sub(r'\s+', ' ', scop)
            info["scop"] = scop
            break
    
    return info

def extract_variants(text):
    variants = {}
    
    pattern1 = r'(?:^|\n)\s*(?:Varianta\s+)?(\d+)(?:\)|\.|:\s*|\s+)(.+?)(?=\n\s*(?:Varianta\s+)?\d+(?:\)|\.|:|\s+)|\Z)'
    matches1 = re.findall(pattern1, text, flags=re.DOTALL | re.IGNORECASE)
    if matches1:
        for nr, content in matches1:
            variants[int(nr)] = content.strip()
    else:
        pattern2 = r'Varianta\s+(\d+)\s*(.*?)(?=Varianta\s+\d+|$)'
        matches2 = re.findall(pattern2, text, flags=re.DOTALL | re.IGNORECASE)
        for nr, content in matches2:
            variants[int(nr)] = content.strip()
    
    if not variants:
        pattern3 = r'\n\s*(\d+)[\)\.]\s*(.+?)(?=\n\s*\d+[\)\.]|\n\s*[A-ZĂȘȚÎ]|\Z)'
        matches3 = re.findall(pattern3, text, flags=re.DOTALL)
        for nr, content in matches3:
            variants[int(nr)] = content.strip()
    
    return variants

# ==== Endpoint FastAPI cu salvare JSON ====

@app.post("/parse-pdf/")
async def parse_pdf(file: UploadFile = File(...)):
    try:
        with pdfplumber.open(file.file) as pdf:
            content = "\n".join(page.extract_text() or "" for page in pdf.pages)
    except Exception as e:
        return {"error": f"Eroare la deschiderea PDF: {e}"}
    
    info = extract_lab_info(content)
    variants = extract_variants(content)
    
    result = {
        "info": info,
        "variants": variants
    }
    
    # Salvăm într-un JSON cu nume unic
    json_dir = "parsed_json"
    os.makedirs(json_dir, exist_ok=True)
    safe_name = file.filename.replace(".pdf", "").replace(" ", "_")
    json_path = os.path.join(json_dir, f"{safe_name}.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=4)
    
    return result

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
