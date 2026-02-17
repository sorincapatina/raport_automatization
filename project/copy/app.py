import streamlit as st
import requests

st.title("Laborator PDF Parser")

uploaded_file = st.file_uploader("Alege fișierul PDF", type=["pdf"])

if uploaded_file is not None:
    with st.spinner("Se procesează PDF-ul..."):
        # important: trimite fișierul ca bytes și include tipul MIME
        files = {
            "file": (uploaded_file.name, uploaded_file.getvalue(), "application/pdf")
        }
        try:
            response = requests.post("http://127.0.0.1:8000/parse-pdf/", files=files)
            data = response.json()
            
            if "error" in data:
                st.error(data["error"])
            else:
                st.subheader("Informații laborator")
                info = data["info"]
                st.write(f"**Număr:** {info.get('numar')}")
                st.write(f"**Tema:** {info.get('tema')}")
                st.write(f"**Scop:** {info.get('scop')}")
                
                st.subheader("Variante disponibile")
                variants = data["variants"]
                st.write(list(variants.keys()))
                
                selected = st.selectbox("Alege varianta", options=[None]+list(variants.keys()))
                if selected:
                    st.text_area(f"Varianta {selected}", variants[selected], height=300)
        except Exception as e:
            st.error(f"Eroare la conectarea cu serverul: {e}")
