import re
def get_source(document: dict) -> str:

    return (
        document.get("document")
        or document.get("source")
        or "Unknown source"
    )


def format_context(documents: list[dict]) -> str:

    context_parts = []

    for document in documents:

        source = get_source(document)
        page = document.get("page", "Unknown")
        text = document.get("text", "")

        context_parts.append(
            f"Source: {source}\n"
            f"Page: {page}\n"
            f"Content:\n{text}"
        )

    return "\n\n".join(context_parts)


def extract_citations(documents: list[dict]) -> list[dict]:

    citations = []
    seen = set()

    for document in documents:

        source = get_source(document)
        page = document.get("page", "Unknown")

        key = (source, page)

        if key not in seen:

            seen.add(key)

            citations.append({
                "source": source,
                "page": page
            })

    return citations


def extract_answer_citations(
    answer: str,
    documents: list[dict]
) -> list[dict]:

    valid_citations = {
        (get_source(doc), str(doc.get("page", "Unknown"))): {
            "source": get_source(doc),
            "page": doc.get("page", "Unknown")
        }
        for doc in documents
    }

    pattern = r"\[Source:\s*(.+?),\s*Page:\s*(\d+)\s*\]"

    matches = re.findall(
        pattern,
        answer,
        flags=re.IGNORECASE
    )

    citations = []
    seen = set()

    for source, page in matches:

        key = (source.strip(), page.strip())

        if key in valid_citations and key not in seen:

            citations.append(valid_citations[key])
            seen.add(key)

    return citations