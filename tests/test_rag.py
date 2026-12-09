from rag.retriever import retrieve_documents
from rag.citations import format_context, extract_citations
from rag.pipeline import run_rag, ABSTENTION_MESSAGE


DOCUMENTS = [
    {
        "text": "The minimum attendance requirement is 80%.",
        "source": "regulations.pdf",
        "page": 5
    },
    {
        "text": "Students must complete 150 credits to graduate.",
        "source": "syllabus.pdf",
        "page": 12
    }
]


def test_retrieval():
    results = retrieve_documents(
        "What is the attendance requirement?",
        DOCUMENTS
    )

    assert len(results) == 1
    assert results[0]["source"] == "regulations.pdf"


def test_no_relevant_documents():
    results = retrieve_documents(
        "What is the hostel fee?",
        DOCUMENTS
    )

    assert results == []


def test_context_formatting():
    context = format_context(DOCUMENTS)

    assert "Source: regulations.pdf" in context
    assert "Page: 5" in context
    assert "80%" in context


def test_citations():
    citations = extract_citations(DOCUMENTS)

    assert len(citations) == 2
    assert citations[0]["source"] == "regulations.pdf"
    assert citations[0]["page"] == 5


def test_duplicate_citations():
    citations = extract_citations(
        [DOCUMENTS[0], DOCUMENTS[0]]
    )

    assert len(citations) == 1


def test_pipeline_answer(monkeypatch):
    monkeypatch.setattr(
        "rag.pipeline.generate_answer",
        lambda prompt: "The attendance requirement is 80%."
    )

    result = run_rag(
        "What is the attendance requirement?",
        DOCUMENTS
    )

    assert "80%" in result["answer"]
    assert result["retrieved_count"] == 1
    assert result["citations"][0]["page"] == 5


def test_pipeline_abstention():
    result = run_rag(
        "What is the hostel fee?",
        DOCUMENTS
    )

    assert result["answer"] == ABSTENTION_MESSAGE
    assert result["citations"] == []
    assert result["retrieved_count"] == 0