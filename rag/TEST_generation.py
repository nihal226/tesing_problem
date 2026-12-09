from rag.prompts import build_prompt
from rag.generator import generate_answer

# Dummy document context for testing
context = """
Source: sample_document.pdf
Page: 1

The minimum attendance requirement is 80%.
Students must complete 150 credits to graduate.
"""

questions = [
    "What is the minimum attendance requirement?",
    "What is the college hostel fee?"
]

for question in questions:
    prompt = build_prompt(question, context)
    answer = generate_answer(prompt)

    print("Question:", question)
    print("Answer:", answer)
    print("-" * 50)