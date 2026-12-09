from rag.retriever import retrieve_documents

documents = [
    {
        "text": "The minimum attendance requirement is 80%.",
        "source": "regulations.pdf",
        "page": 5
    },
    {
        "text": "Students must complete 150 credits to graduate.",
        "source": "syllabus.pdf",
        "page": 12
    },
    {
        "text": "The semester examination lasts three hours.",
        "source": "exam_rules.pdf",
        "page": 8
    }
]

questions = [
    "What is the minimum attendance requirement?",
    "How many credits are required?",
    "What is the hostel fee?"
]

for question in questions:
    results = retrieve_documents(question, documents)

    print("Question:", question)
    print("Retrieved documents:", results)
    print("-" * 50)