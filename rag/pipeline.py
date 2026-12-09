from rag.retriever import retrieve_documents
from rag.citations import format_context, extract_citations
from rag.prompts import build_prompt
from rag.generator import generate_answer


ABSTENTION_MESSAGE = (
    "I could not find sufficient information "
    "in the provided documents."
)


def run_rag(
    question: str,
    documents: list[dict],
    top_k: int = 5
) -> dict:

    # Step 1: Retrieve relevant documents
    retrieved_docs = retrieve_documents(
        question, documents, top_k
    )

    # Step 2: Abstain if no documents are found
    if not retrieved_docs:
        return {
            "question": question,
            "answer": ABSTENTION_MESSAGE,
            "citations": [],
            "retrieved_count": 0
        }

    # Step 3: Format document context
    context = format_context(retrieved_docs)

    # Step 4: Build the prompt
    prompt = build_prompt(question, context)

    # Step 5: Generate the answer
    answer = generate_answer(prompt).strip()

    # Step 6: Collect evidence references
    if not answer or ABSTENTION_MESSAGE.lower() in answer.lower():
        answer = ABSTENTION_MESSAGE
        citations = []
    else:
        citations = extract_citations(retrieved_docs)

    # Step 7: Return structured response
    return {
        "question": question,
        "answer": answer,
        "citations": citations,
        "retrieved_count": len(retrieved_docs)
    }