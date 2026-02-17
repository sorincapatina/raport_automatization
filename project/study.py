import pdfplumber
import re 

def read_file(file_path):
    try:
        with pdfplumber.open(file_path) as pdf:
            text = "/n".join(page.extract_text() or "" for page in pdf.pages)
        return text
    except Exception as e:
        print("Error reading PDF", e)
        return ""
        
def extract_lab_info(text):
    info = {
        "numar": None,
        "tema": None,
        "scop": None
    }
    match_num = re.search(r"(laborator|lab|nr)\s*\.?\s*(\d+)", text, flags=re.IGNORECASE)
    if match_num:
        info["numar"] = match_num.group(2)
    
    # ---------- Парсим тему ----------
    match_tema = re.search(r"tema\s*:?\s*(.*)", text, flags=re.IGNORECASE)
    if match_tema:
        info["tema"] = match_tema.group(1).strip()

    # ---------- Парсим цель ----------
    match_scop = re.search(r"scop(?:ul)?\s*:?\s*(.*)", text, flags=re.IGNORECASE)
    if match_scop:
        info["scop"] = match_scop.group(1).strip()

    return info

text = read_file("filepdf/Lab1Rom.pdf")
info = extract_lab_info(text)

print(info)