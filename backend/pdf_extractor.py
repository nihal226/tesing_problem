
import pymupdf
from pathlib import Path


def extract_pdf(file_bytes: bytes, filename: str) -> list[dict]:
    pages = []

    with pymupdf.open(stream=file_bytes, filetype="pdf") as document:

        for page_number, page in enumerate(document, start=1):

            text = page.get_text("text", sort=True).strip()

            if text:
                pages.append({
                    "document": filename,
                    "page": page_number,
                    "text": text
                })

    return pages


# Independent testing
if __name__ == "__main__":

    raw_folder = Path("data/raw")

    for pdf_path in raw_folder.glob("*.pdf"):

        print(f"\nProcessing: {pdf_path.name}")

        pages = extract_pdf(
            pdf_path.read_bytes(),
            pdf_path.name
        )

        print(f"Extracted pages: {len(pages)}")

        if pages:
            print(f"Page number: {pages[0]['page']}")
            print(f"Text preview:\n{pages[0]['text'][:500]}")

        print("-" * 60)
