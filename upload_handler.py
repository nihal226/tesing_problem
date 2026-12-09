from pathlib import Path
from uuid import uuid4

UPLOAD_DIR = Path(__file__).resolve().parent / "data" / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


def save_uploaded_files(uploaded_files):
    saved_files = []

    for file in uploaded_files:
        filename = Path(file.name).name

        if not filename.lower().endswith(".pdf"):
            raise ValueError("Only PDF files are allowed.")

        if not file.getbuffer()[:5].tobytes() == b"%PDF-":
            raise ValueError(f"Invalid PDF: {filename}")

        file_path = UPLOAD_DIR / f"{uuid4().hex}_{filename}"

        with open(file_path, "wb") as f:
            f.write(file.getbuffer())

        saved_files.append(str(file_path))

    return saved_files