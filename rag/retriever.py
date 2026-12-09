import re

from backend.config import COLLECTION_NAME, TOP_K


SEMESTER_ALIASES = {
    1: ("first", "1st", "1", "i"),
    2: ("second", "2nd", "2", "ii"),
    3: ("third", "3rd", "3", "iii"),
    4: ("fourth", "4th", "4", "iv"),
    5: ("fifth", "5th", "5", "v"),
    6: ("sixth", "6th", "6", "vi"),
    7: ("seventh", "7th", "7", "vii"),
    8: ("eighth", "8th", "8", "viii"),
}

ROMAN_NUMERALS = {
    1: "I",
    2: "II",
    3: "III",
    4: "IV",
    5: "V",
    6: "VI",
    7: "VII",
    8: "VIII",
}

DEPARTMENT_DOCUMENTS = {
    "cse": (
        "btech-detiled-syllabi-2017--_"
        "ac25109c-ff83-4041-b676-c3e437dece27_0.pdf"
    ),
    "ece": "ECED_B.Tech_Syllabus__Final_09-04-2026.pdf",
}


def detect_department(question: str) -> str | None:

    question = question.lower()

    cse = bool(re.search(
        r"\bcse\b|computer science",
        question
    ))

    ece = bool(re.search(
        r"\bece\b|\beced\b|electronics\s*(?:and|&)\s*communication",
        question
    ))

    if cse and not ece:
        return "cse"

    if ece and not cse:
        return "ece"

    return None


def detect_semester(question: str) -> int | None:

    question = question.lower()

    matches = []

    for number, aliases in SEMESTER_ALIASES.items():

        alternatives = "|".join(
            re.escape(alias) for alias in aliases
        )

        pattern = (
            rf"\b(?:{alternatives})[\s-]+semester\b"
            rf"|\bsemester[\s-]+(?:{alternatives})\b"
        )

        if re.search(pattern, question):
            matches.append(number)

    return matches[0] if len(matches) == 1 else None


def retrieve_documents(
    question: str,
    documents: list[dict],
    top_k: int = TOP_K
) -> list[dict]:

    if not question.strip() or top_k <= 0:
        return []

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

        document_words = set(
            re.findall(r"\w+", text)
        )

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


def retrieve_from_qdrant(
    question: str,
    top_k: int = TOP_K,
    score_threshold: float = 0.3
) -> list[dict]:

    if not question.strip() or top_k <= 0:
        return []

    from backend.embeddings import get_embedding_model
    from backend.vector_store import get_qdrant_client
    from qdrant_client.models import (
        Filter,
        FieldCondition,
        MatchValue
    )

    client = get_qdrant_client()

    if not client.collection_exists(COLLECTION_NAME):
        return []

    department = detect_department(question)
    semester = detect_semester(question)

    query_filter = None
    search_query = question

    syllabus_query = bool(re.search(
        r"\b(?:syllabus|syllabi|curriculum|courses?|subjects?|credits?)\b",
        question.lower()
    ))

    regulation_query = bool(re.search(
        r"\b(?:attendance|regulations?|ordinances?|examinations?|exams?|condonation)\b",
        question.lower()
    ))

    if department and syllabus_query and not regulation_query:

        query_filter = Filter(
            must=[
                FieldCondition(
                    key="document",
                    match=MatchValue(
                        value=DEPARTMENT_DOCUMENTS[department]
                    )
                )
            ]
        )

    if semester:

        roman = ROMAN_NUMERALS[semester]

        search_query = (
            f"{question} Semester {roman} "
            f"Semester {semester}"
        )

    model = get_embedding_model()

    query_vector = model.encode(
        search_query,
        normalize_embeddings=True,
        convert_to_numpy=True
    ).tolist()

    results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector,
        query_filter=query_filter,
        limit=max(30, top_k),
        score_threshold=score_threshold,
        with_payload=True
    ).points

    documents = []

    for result in results:

        if not result.payload:
            continue

        text = result.payload.get("text", "")

        if len(text.split()) < 12:
            continue

        semantic_score = float(result.score)

        ranking_score = semantic_score

        if semester:

            roman = ROMAN_NUMERALS[semester]

            semester_pattern = (
                rf"(?im)^\s*semester\s+"
                rf"(?:{roman}|{semester})\b"
            )

            if re.search(semester_pattern, text):
                ranking_score += 0.35

        documents.append({
            **result.payload,
            "score": semantic_score,
            "ranking_score": ranking_score
        })

    documents.sort(
        key=lambda document: document["ranking_score"],
        reverse=True
    )

    return documents[:top_k]