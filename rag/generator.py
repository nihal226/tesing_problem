from google import genai
from rag.config import GEMINI_API_KEY, GEMINI_MODEL

# Initialize Gemini client
client = genai.Client(api_key=GEMINI_API_KEY)


def generate_answer(prompt: str) -> str:
    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt
    )

    return response.text or ""


# Test answer generation
if __name__ == "__main__":
    question = "Explain RAG in three simple sentences."

    answer = generate_answer(question)

    print("Question:", question)
    print("\nAnswer:", answer)