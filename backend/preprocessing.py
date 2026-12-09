
import re
import unicodedata


def clean_text(text: str) -> str:
    text = unicodedata.normalize("NFC", text)

    text = text.replace("\r\n", "\n").replace("\r", "\n")

    text = text.replace("\u200b", "")
    text = text.replace("\u00ad", "")
    text = text.replace("\x00", "")

    text = re.sub(r"[ \t]+", " ", text)

    text = "\n".join(
        line.strip() for line in text.split("\n")
    )

    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def preprocess_pages(pages: list[dict]) -> list[dict]:
    cleaned_pages = []

    for page in pages:
        cleaned_text = clean_text(page["text"])

        if cleaned_text:
            cleaned_pages.append({
                **page,
                "text": cleaned_text
            })

    return cleaned_pages


# Independent testing
if __name__ == "__main__":
    from pathlib import Path
    from backend.pdf_extractor import extract_pdf

    for pdf_path in Path("data/raw").glob("*.pdf"):
        pages = extract_pdf(
            pdf_path.read_bytes(),
            pdf_path.name
        )

        cleaned_pages = preprocess_pages(pages)

        print(f"\nDocument: {pdf_path.name}")
        print(f"Original pages: {len(pages)}")
        print(f"Cleaned pages: {len(cleaned_pages)}")

        if cleaned_pages:
            print("\nBefore cleaning:")
            print(pages[0]["text"][:500])

            print("\nAfter cleaning:")
            print(cleaned_pages[0]["text"][:500])

        print("-" * 60)
