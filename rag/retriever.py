import re


def retrieve_documents(
    question: str,
    documents: list[dict],
    top_k: int = 5
) -> list[dict]:

    question_words = set(
        re.findall(r"\w+", question.lower())
    )

    stop_words = {
        "what", "is", "the", "a", "an",
        "of", "in", "to", "for", "how",
        "are", "and", "does", "do"
    }

    question_words -= stop_words

    scored_documents = []

    for document in documents:
        text = document.get("text", "").lower()
        document_words = set(re.findall(r"\w+", text))

        score = len(question_words & document_words)

        if score > 0:
            scored_documents.append((score, document))

    scored_documents.sort(
        key=lambda item: item[0],
        reverse=True
    )

    return [
        document
        for score, document in scored_documents[:top_k]
    ]