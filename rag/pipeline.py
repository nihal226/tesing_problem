from backend.config import TOP_K

from rag.retriever import (
    retrieve_documents,
    retrieve_from_qdrant
)

from rag.citations import format_context, extract_answer_citations
from rag.prompts import build_prompt
from rag.generator import generate_answer, GenerationError


ABSTENTION_MESSAGE = (
    "I could not find sufficient information "
    "in the provided documents."
)

GENERATION_ERROR_MESSAGE = (
    "The AI service is currently unavailable. "
    "Please try again later."
)


def run_rag(
    question: str,
    documents: list[dict] | None = None,
    top_k: int = TOP_K
) -> dict:

    # Step 1: Retrieve relevant documents
    if not question.strip() or top_k <= 0:
        retrieved_docs = []

    elif documents is None:
        retrieved_docs = retrieve_from_qdrant(
            question,
            top_k=top_k
        )

    else:
        retrieved_docs = retrieve_documents(
            question,
            documents,
            top_k
        )

    # Step 2: Handle insufficient documents
    if not retrieved_docs:
        return {
            "question": question,
            "answer": ABSTENTION_MESSAGE,
            "citations": [],
            "retrieved_count": 0
        }

    # Step 3: Format context
    context = format_context(retrieved_docs)

    # Step 4: Build prompt
    prompt = build_prompt(question, context)

    # Step 5: Generate answer with error handling
    try:
        answer = generate_answer(prompt).strip()

    except GenerationError as error:

        print(f"Generation error: {error}")

        return {
            "question": question,
            "answer": GENERATION_ERROR_MESSAGE,
            "citations": [],
            "retrieved_count": len(retrieved_docs),
            "error": "generation_failed"
        }

    # Step 6: Collect validated answer citations
    if not answer or ABSTENTION_MESSAGE.lower() in answer.lower():
        answer = ABSTENTION_MESSAGE
        citations = []
    else:
        citations = extract_answer_citations(
            answer,
            retrieved_docs
        )

    # Step 7: Return structured response
    return {
        "question": question,
        "answer": answer,
        "citations": citations,
        "retrieved_count": len(retrieved_docs)
    }