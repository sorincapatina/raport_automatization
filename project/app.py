import streamlit as st
import requests
import subprocess
import os

st.set_page_config(page_title="Automatizare Raport", layout="wide")
st.title("📄 Automatizare Raport Laborator")

# ---------------- PDF Upload ----------------
st.header("1️⃣ Încarcă fișier PDF")
uploaded_file = st.file_uploader("Alege fișierul PDF", type=["pdf"])

pdf_data = None
variants = {}

if uploaded_file is not None:
    with st.spinner("Se procesează PDF-ul..."):
        files = {
            "file": (uploaded_file.name, uploaded_file.getvalue(), "application/pdf")
        }
        try:
            response = requests.post("http://127.0.0.1:8000/parse-pdf/", files=files)
            pdf_data = response.json()
            
            if "error" in pdf_data:
                st.error(pdf_data["error"])
            else:
                info = pdf_data.get("info", {})
                variants = pdf_data.get("variants", {})
                
                st.subheader("📌 Informații laborator")
                st.write(f"**Număr:** {info.get('numar')}")
                st.write(f"**Tema:** {info.get('tema')}")
                st.write(f"**Scop:** {info.get('scop')}")
                
                st.subheader("📂 Variante disponibile")
                if variants:
                    selected = st.selectbox("Alege varianta", options=list(variants.keys()))
                    if selected:
                        st.text_area(f"Varianta {selected}", variants[selected], height=150)
                else:
                    st.info("Nu s-au găsit variante în PDF.")
        except Exception as e:
            st.error(f"Eroare la conectarea cu serverul: {e}")

# ---------------- Date utilizator ----------------
st.header("2️⃣ Completează datele personale")
student_name = st.text_input("Numele și prenumele studentului")
professor_name = st.text_input("Numele și prenumele profesorului")
group = st.text_input("Grupa studentului")
subject = st.text_input("Denumirea cursului")  # câmp adăugat

# ---------------- Capitole dinamice ----------------
st.subheader("Capitole")
chapters = []
num_chapters = st.number_input("Număr capitole", min_value=1, max_value=20, value=1, step=1)

for i in range(1, num_chapters + 1):
    chapter_title = st.text_input(f"Titlul capitolului {i}", key=f"chapter_{i}")
    chapters.append(chapter_title.strip())

# ---------------- Buton Generare Raport ----------------
if st.button("📑 Generează raport"):
    # Curățăm capitolele goale
    chapters = [c for c in chapters if c]

    # Validare simplă
    if not student_name.strip() or not professor_name.strip() or not group.strip() or not chapters or not subject.strip():
        st.error("Trebuie completate toate câmpurile și cel puțin un capitol.")
    else:
        payload = {
            "student_name": student_name.strip(),
            "professor_name": professor_name.strip(),
            "group": group.strip(),
            "subject": subject.strip(),
            "chapters": chapters
        }

        # Trimite datele la insert.py
        try:
            response = requests.post("http://127.0.0.1:8000/insert-data/", json=payload)
            result = response.json()
            if "error" in result:
                st.error(f"Eroare la salvarea datelor: {result['error']}")
            else:
                st.success("✅ Datele au fost salvate cu succes!")
        except Exception as e:
            st.error(f"Eroare la conectarea cu serverul: {e}")

        # Apelează generate_report.py
        try:
            subprocess.run(["python3", "scripts/generate_report.py"], check=True)
            st.success("📄 Raportul a fost generat! Vezi folderul 'reports'.")
            report_file = os.path.join("reports", "final_report.docx")
            if os.path.exists(report_file):
                st.markdown(f"[Deschide raportul generat]({report_file})")
        except subprocess.CalledProcessError as e:
            st.error(f"Eroare la generarea raportului: {e}")
