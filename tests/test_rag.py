import pytest
from types import SimpleNamespace
from google.genai import errors

from rag import generator
from rag.generator import GenerationError

from rag.retriever import (
    retrieve_documents,
    detect_department,
    detect_semester
)

from rag.citations import (
    format_context,
    extract_citations,
    extract_answer_citations
)

from rag.pipeline import (
    run_rag,
    ABSTENTION_MESSAGE,
    GENERATION_ERROR_MESSAGE
)


# Sample documents for testing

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


# Department and semester detection tests

def test_department_detection_cse():
    assert detect_department(
        "What are the CSE courses?"
    ) == "cse"


def test_department_detection_ece():
    assert detect_department(
        "Electronics and Communication Engineering courses"
    ) == "ece"


def test_semester_detection():
    assert detect_semester("third semester") == 3
    assert detect_semester("Semester VI") == 6
    assert detect_semester("6th semester") == 6


# Backend metadata test

def test_backend_metadata():
    documents = [
        {
            "document": "ece_syllabus.pdf",
            "page": 13,
            "text": "Wireless Communication"
        }
    ]

    citations = extract_citations(documents)

    assert citations == [
        {"source": "ece_syllabus.pdf", "page": 13}
    ]


# Generator reliability tests

def test_generator_retry_success(monkeypatch):
    calls = []

    def mock_generate(**kwargs):
        calls.append(1)

        if len(calls) == 1:
            raise errors.ServerError(
                503,
                {"error": {"message": "Unavailable"}}
            )

        return SimpleNamespace(text="Successful answer")

    monkeypatch.setattr(
        generator.client.models,
        "generate_content",
        mock_generate
    )

    monkeypatch.setattr(
        generator.time,
        "sleep",
        lambda seconds: None
    )

    assert generator.generate_answer("Test") == "Successful answer"
    assert len(calls) == 2


def test_generator_retry_exhausted(monkeypatch):
    calls = []

    def mock_generate(**kwargs):
        calls.append(1)

        raise errors.ServerError(
            503,
            {"error": {"message": "Unavailable"}}
        )

    monkeypatch.setattr(
        generator.client.models,
        "generate_content",
        mock_generate
    )

    monkeypatch.setattr(
        generator.time,
        "sleep",
        lambda seconds: None
    )

    with pytest.raises(GenerationError):
        generator.generate_answer("Test")

    assert len(calls) == generator.MAX_ATTEMPTS


# Pipeline error handling test

def test_pipeline_generation_error(monkeypatch):

    def mock_generate(prompt):
        raise GenerationError("Service unavailable")

    monkeypatch.setattr(
        "rag.pipeline.generate_answer",
        mock_generate
    )

    result = run_rag(
        "What is the attendance requirement?",
        DOCUMENTS
    )

    assert result["answer"] == GENERATION_ERROR_MESSAGE
    assert result["error"] == "generation_failed"
    assert result["citations"] == []
    assert result["retrieved_count"] == 1


# Qdrant integration test

def test_pipeline_qdrant_integration(monkeypatch):

    monkeypatch.setattr(
        "rag.pipeline.retrieve_from_qdrant",
        lambda question, top_k: [
            {
                "document": "regulations.pdf",
                "page": 10,
                "text": "Minimum attendance is 80%."
            }
        ]
    )

    monkeypatch.setattr(
        "rag.pipeline.generate_answer",
        lambda prompt: (
            "Minimum attendance is 80%. "
            "[Source: regulations.pdf, Page: 10]"
        )
    )

    result = run_rag("What is the minimum attendance?")

    assert "80%" in result["answer"]
    assert result["retrieved_count"] == 1
    assert result["citations"][0]["page"] == 10


# Retrieval tests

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


# Context formatting test

def test_context_formatting():
    context = format_context(DOCUMENTS)

    assert "Source: regulations.pdf" in context
    assert "Page: 5" in context
    assert "80%" in context


# Basic citation tests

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


# Pipeline answer and abstention tests

def test_pipeline_answer(monkeypatch):

    monkeypatch.setattr(
        "rag.pipeline.generate_answer",
        lambda prompt: (
            "The attendance requirement is 80%. "
            "[Source: regulations.pdf, Page: 5]"
        )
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


# Advanced citation validation tests

def test_selective_citations():
    answer = (
        "Attendance is 80%. "
        "[Source: regulations.pdf, Page: 5]"
    )

    result = extract_answer_citations(answer, DOCUMENTS)

    assert result == [
        {"source": "regulations.pdf", "page": 5}
    ]


def test_invalid_answer_citations():
    answer = (
        "[Source: fake.pdf, Page: 99] "
        "[Source: regulations.pdf, Page: 100]"
    )

    assert extract_answer_citations(answer, DOCUMENTS) == []


def test_duplicate_answer_citations():
    answer = (
        "[Source: regulations.pdf, Page: 5] "
        "[Source: regulations.pdf, Page: 5]"
    )

    result = extract_answer_citations(answer, DOCUMENTS)

    assert len(result) == 1


def test_missing_answer_citations():
    answer = "The attendance requirement is 80%."

    assert extract_answer_citations(answer, DOCUMENTS) == []