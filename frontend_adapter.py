from pathlib import Path


def process_documents(file_paths):
    """
    Temporary interface for Nihal's ingestion pipeline.
    """

    for path in file_paths:
        if not Path(path).is_file():
            raise FileNotFoundError(path)

    return {
        "status": "mock",
        "total_files": len(file_paths),
        "message": "Files saved. Ingestion integration pending."
    }


def generate_answer(question, file_paths):
    """
    Temporary interface for Niranjan's RAG pipeline.
    """

    if not file_paths:
        return "Please upload and process PDF files first."

    return (
        f"Your question: {question}\n\n"
        f"Available PDFs: {len(file_paths)}\n\n"
        "AI backend integration is pending."
    )