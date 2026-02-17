import pdfplumber
import re
import json

# ===== Helper universal pentru fallback =====
def safe(default=None):
    """Wrapper simplu pentru folosire în except-uri"""
    return default

# ===== Funcții robuste de parsare =====

def extract_lab_info(text):
    info = {"numar": None, "tema": None, "scop": None}

    try:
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
    except Exception:
        info["numar"] = None

    try:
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
    except Exception:
        info["tema"] = None

    try:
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
    except Exception:
        info["scop"] = None
    
    return info


def extract_variants(text):
    # întotdeauna returnăm dict; dacă parsingul nu merge → dict gol
    variants = {}

    try:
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
    except Exception:
        # Dacă eșuează toate regex-urile, returnăm dict gol
        return {}

    return variants

def stringify_nones(obj):
    if isinstance(obj, dict):
        return {k: stringify_nones(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [stringify_nones(x) for x in obj]
    if obj is None:
        return "None"
    return obj

# ===== Parsare PDF cu fallback complet =====

def parse_pdf(file):
    try:
        with pdfplumber.open(file) as pdf:
            content = "\n".join(page.extract_text() or "" for page in pdf.pages)
    except Exception:
        raw_result = {
            "info": {"numar": None, "tema": None, "scop": None},
            "variants": {}
        }
        return stringify_nones(raw_result)

    info = extract_lab_info(content)
    variants = extract_variants(content)

    # garantăm structură completă indiferent ce se întâmplă
    return {
        "info": {
            "numar": info.get("numar"),
            "tema": info.get("tema"),
            "scop": info.get("scop")
        },
        "variants": variants if isinstance(variants, dict) else {}
    }

print(parse_pdf("filepdf/Lab1Rom.pdf"))
