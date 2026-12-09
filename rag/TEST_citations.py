from rag.citations import format_context, extract_citations

documents = [
    {
        "text": "The minimum attendance requirement is 80%.",
        "source": "regulations.pdf",
        "page": 5
    },
    {
        "text": "Students must complete 150 credits.",
        "source": "syllabus.pdf",
        "page": 12
    },
    {
        "text": "Attendance is mandatory for all students.",
        "source": "regulations.pdf",
        "page": 5
    }
]

print("FORMATTED CONTEXT:")
print(format_context(documents))

print("\nEXTRACTED CITATIONS:")
print(extract_citations(documents))