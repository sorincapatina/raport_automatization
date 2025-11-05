from docx import Document

def replace_all(doc, old, new):
    for p in doc.paragraphs:
        if old in p.text:
            p.text = p.text.replace(old, new)
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                if old in cell.text:
                    cell.text = cell.text.replace(old, new)

stdname = input("Introdu numele tău: ")
group = input("Introdu grupa ta: ")
subject = input("Introdu denumirea disciplinei: ")
topic = input("Introdu tema laboratorului: ")
teacher = input("Introdu numele profesorului: ")
numarul = input("Lucrarea de laborator numarul: ")


doc = Document("report_template.docx")

replace_all(doc, "{{stdname}}", stdname)
replace_all(doc, "{{GROUP}}", group)
replace_all(doc, "{{COURSE}}", subject)
replace_all(doc, "{{TOPIC}}", topic)
replace_all(doc, "{{teachername}}", teacher)

doc.save("final_report.docx")
