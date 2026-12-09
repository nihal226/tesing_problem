def format_context(documents: list[dict]) -> str:
    context_parts = []

    for document in documents:
        source = document.get("source", "Unknown source")
        page = document.get("page", "Unknown page")
        text = document.get("text", "")

        context_parts.append(
            f"Source: {source}\n"
            f"Page: {page}\n\n"
            f"{text}"
        )

    return "\n\n---\n\n".join(context_parts)


def extract_citations(documents: list[dict]) -> list[dict]:
    citations = []

    for document in documents:
        citation = {
            "source": document.get("source", "Unknown source"),
            "page": document.get("page", "Unknown page")
        }

        if citation not in citations:
            citations.append(citation)

    return citations