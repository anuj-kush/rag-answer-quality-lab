
import json
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

from app.services.rag_service import generate_rag_answer

DATASET_PATH = Path(__file__).parent / "test_questions.json"

with open(DATASET_PATH, "r", encoding="utf-8") as file:
    questions = json.load(file)

unanswerable_questions = [
    item for item in questions if not item["answerable"]
]

print("\n===== UNANSWERABLE QUESTION TEST =====\n")

for item in unanswerable_questions:
    result = generate_rag_answer(
        question=item["question"],
        top_k=5
    )

    print("Question:", item["question"])
    print("Generated answer:", result["answer"])
    print("-" * 70)
