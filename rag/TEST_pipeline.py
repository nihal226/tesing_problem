from rag.pipeline import run_rag
import json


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
    "How many credits are required to graduate?",
    "What is the duration of the semester examination?",
    "What is the hostel fee?"
]

for question in questions:
    result = run_rag(question, documents)

    print(json.dumps(result, indent=4))
    print("-" * 60)