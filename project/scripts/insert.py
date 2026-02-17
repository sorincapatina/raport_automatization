import json
import os

DB_PATH = os.path.join("data", "database.json")

def validate_input(payload: dict):
    """
    Verifică dacă toate câmpurile obligatorii sunt completate corect.
    Cheile sunt exact cele trimise de Streamlit.
    """
    required_fields = ["student_name", "professor_name", "group", "subject", "chapters"]  # <-- adăugat subject

    for field in required_fields:
        if field not in payload:
            raise ValueError(f"Lipseste câmpul obligatoriu: {field}")

        value = payload[field]

        # Verificăm șiruri goale sau doar spații
        if isinstance(value, str) and not value.strip():
            raise ValueError(f"Câmpul '{field}' nu poate fi gol")

        # Verificăm lista capitole
        if field == "chapters":
            if not isinstance(value, list) or not value:
                raise ValueError("Capitole trebuie să fie o listă non-goală")
            for i, chapter in enumerate(value):
                if not isinstance(chapter, str) or not chapter.strip():
                    raise ValueError(f"Capitolul {i+1} este gol sau invalid")

def insert_student_entry(payload: dict):
    """
    Suprascrie complet baza de date cu datele noi primite de la utilizator.
    """
    validate_input(payload)

    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump({"student": payload}, f, ensure_ascii=False, indent=4)

    return payload
