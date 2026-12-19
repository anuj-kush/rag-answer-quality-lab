
from google import genai
from app.config import GEMINI_API_KEY, GEMINI_MODEL


class LLMService:
    def __init__(self):
        if not GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY is missing from .env")

        self.client = genai.Client(api_key=GEMINI_API_KEY)
        self.model = GEMINI_MODEL

    def generate_answer(self, question, context):
        prompt = f"""
You are a helpful question-answering assistant.

Answer the user's question using ONLY the provided context.

Rules:
1. Do not invent information.
2. If the answer is not available in the context, say:
   "I could not find the answer in the provided documents."
3. Keep the answer clear and concise.

Context:
{context}

Question:
{question}

Answer:
"""

        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt
        )

        return response.text or "No answer was generated."


llm_service = LLMService()
