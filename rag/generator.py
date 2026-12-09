import time

from google import genai
from google.genai import errors

from rag.config import GEMINI_API_KEY, GEMINI_MODEL


client = genai.Client(api_key=GEMINI_API_KEY)

MAX_ATTEMPTS = 3
INITIAL_DELAY = 2

RETRYABLE_STATUS_CODES = {
    429,
    500,
    502,
    503,
    504
}


class GenerationError(Exception):
    """Raised when Gemini answer generation fails."""
    pass


def generate_answer(prompt: str) -> str:

    for attempt in range(MAX_ATTEMPTS):

        try:

            response = client.models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt
            )

            return response.text or ""

        except errors.APIError as error:

            status_code = getattr(error, "code", None)

            if status_code not in RETRYABLE_STATUS_CODES:
                raise GenerationError(
                    f"Gemini API request failed (HTTP {status_code})."
                ) from error

            if attempt == MAX_ATTEMPTS - 1:
                raise GenerationError(
                    "Gemini is temporarily unavailable. "
                    "Please try again later."
                ) from error

            delay = INITIAL_DELAY * (2 ** attempt)

            print(
                f"Gemini API error {status_code}. "
                f"Retrying in {delay} seconds..."
            )

            time.sleep(delay)


if __name__ == "__main__":

    question = "Explain RAG in three simple sentences."

    try:

        answer = generate_answer(question)

        print("Question:", question)
        print("\nAnswer:", answer)

    except GenerationError as error:

        print("Generation failed:", error)