from docx import Document
from docx.shared import Pt
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

def replace_and_format(doc, old, new, size=14):
    for p in doc.paragraphs:
        for run in p.runs:
            if old in run.text:
                run.text = run.text.replace(old, new)
                run.font.size = Pt(size)

    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    for run in p.runs:
                        if old in run.text:
                            run.text = run.text.replace(old, new)
                            run.font.size = Pt(size)    

def add_table_of_contents(doc):
    p = doc.add_paragraph()
    fld = OxmlElement('w:fldSimple')
    fld.set(qn('w:instr'), 'TOC \\o "1-3" \\h \\z \\u')
    p._p.append(fld)

# ------------------ MAIN ------------------

stdname = input("Introdu numele tău: ")
group = input("Introdu grupa ta: ")
subject = input("Introdu denumirea disciplinei: ")
topic = input("Introdu tema laboratorului: ")
teacher = input("Introdu numele profesorului: ")
numarul = input("Lucrarea de laborator numarul: ")

doc = Document("report_template.docx")

replace_and_format(doc, "{{stdname}}", stdname)
replace_and_format(doc, "{{GROUP}}", group)
replace_and_format(doc, "{{COURSE}}", subject)
replace_and_format(doc, "{{TOPIC}}", topic)
replace_and_format(doc, "{{teachername}}", teacher)
replace_and_format(doc, "{{NR}}", numarul)

# ----- PAGE 2: CUPRINS -----
doc.add_page_break()
p = doc.add_paragraph("Cuprins")
p.style = 'Heading 1'
add_table_of_contents(doc)

# ----- CAPITOLE -----
num_capitole = int(input("Numărul de capitole: "))

for i in range(1, num_capitole + 1):
    doc.add_page_break()
    title = input(f"Introduce titlul capitolului {i}: ")
    p = doc.add_paragraph(title)
    p.style = 'Heading 1'

doc.save("final_report.docx")

print("\nФайл создан: final_report.docx")
print("Открой документ → Правый клик по оглавлению → Update Field → Update entire table")
