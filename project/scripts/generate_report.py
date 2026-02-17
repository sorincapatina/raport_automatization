import json
import os
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_BREAK

TEMPLATE_PATH = os.path.join("templates", "report_template.docx")
OUTPUT_PATH = os.path.join("reports", "final_report.docx")
EXTRACTED_PATH = os.path.join("data", "extracted.json")
DB_PATH = os.path.join("data", "database.json")

def replace_placeholder(doc, placeholder, text, size=14):
    for p in doc.paragraphs:
        if placeholder in p.text:
            for run in p.runs:
                if placeholder in run.text:
                    run.text = run.text.replace(placeholder, text)
                    run.font.size = Pt(size)
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    if placeholder in p.text:
                        for run in p.runs:
                            if placeholder in run.text:
                                run.text = run.text.replace(placeholder, text)
                                run.font.size = Pt(size)

def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def generate_report():
    os.makedirs("reports", exist_ok=True)

    # --- Date extrase din PDF ---
    extracted = load_json(EXTRACTED_PATH)
    info = extracted.get("info", {})
    variants = extracted.get("variants", {})

    # --- Date utilizator ---
    db = load_json(DB_PATH)
    student = db.get("student", {})
    chapters = student.get("chapters", [])
    course_name = student.get("subject", "")

    doc = Document(TEMPLATE_PATH)

    # --- Replace principale ---
    replace_placeholder(doc, "{{stdname}}", student.get("student_name", ""))
    replace_placeholder(doc, "{{GROUP}}", student.get("group", ""))
    replace_placeholder(doc, "{{COURSE}}", student.get("subject", ""))
    replace_placeholder(doc, "{{TOPIC}}", info.get("tema", ""))
    replace_placeholder(doc, "{{teachername}}", student.get("professor_name", ""))
    replace_placeholder(doc, "{{NR}}", info.get("numar", ""))
    replace_placeholder(doc, "{{Scopul lucrării}}", info.get("scop", ""))
    first_variant_content = list(variants.values())[0] if variants else ""
    replace_placeholder(doc, "{{Condiția}}", first_variant_content)

    # --- Introducere capitole după {{Start}} ---
    start_index = None
    for i, p in enumerate(doc.paragraphs):
        if "{{START}}" in p.text:
            start_index = i
            break

    if start_index is not None:
        # Șterge cuvantul cheie {{Start}}
        doc.paragraphs[start_index].clear()

        for idx, chapter in enumerate(chapters):
            # Text uppercase, bold și numerotat
            text = f"{idx + 1}. {chapter.upper()}"
            p = doc.paragraphs[start_index].insert_paragraph_before(text)
            p.style = 'Heading 1'
            for run in p.runs:
                run.font.size = Pt(14)
                run.bold = True
                
            run = p.add_run()
            run.add_break(WD_BREAK.PAGE)

            start_index += 1

    # --- Salvare document ---
    doc.save(OUTPUT_PATH)
    print(f"Raport generat: {OUTPUT_PATH}")
    print("Deschizi Word → click dreapta pe cuprins → Update Field → Update entire table")

if __name__ == "__main__":
    generate_report()
