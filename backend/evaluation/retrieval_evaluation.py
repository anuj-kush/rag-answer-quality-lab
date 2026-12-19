
import json
import sys
from pathlib import Path

import pandas as pd

# Make the backend app importable
BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

from app.services.retrieval import retrieve_documents


DATASET_PATH = Path(__file__).parent / "test_questions.json"
RESULTS_DIR = Path(__file__).parent / "results"


def evaluate_retrieval(top_k=5):
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        questions = json.load(file)

    results = []

    for item in questions:
        question = item["question"]
        expected_sources = item["expected_sources"]
        answerable = item["answerable"]

        retrieved = retrieve_documents(question, top_k=top_k)
        retrieved_sources = [
            result["source"]
            for result in retrieved["results"]
            if result.get("source")
        ]

        # Evaluate only answerable questions for Hit Rate
        if answerable:
            hit = any(
                source in retrieved_sources
                for source in expected_sources
            )
        else:
            hit = None

        results.append({
            "question": question,
            "answerable": answerable,
            "expected_sources": ", ".join(expected_sources),
            "retrieved_sources": ", ".join(retrieved_sources),
            "hit": hit,
            "total_results": retrieved["total_results"]
        })

    df = pd.DataFrame(results)

    answerable_df = df[df["answerable"] == True]

    hit_rate = (
        answerable_df["hit"].sum() / len(answerable_df)
        if len(answerable_df) > 0
        else 0
    )

    output_file = RESULTS_DIR / "retrieval_results.csv"
    df.to_csv(output_file, index=False)

    print("\n===== RETRIEVAL EVALUATION =====")
    print(df.to_string(index=False))
    print(f"\nTop K: {top_k}")
    print(f"Answerable questions: {len(answerable_df)}")
    print(f"Hit Rate@{top_k}: {hit_rate:.2%}")
    print(f"\nResults saved to: {output_file}")


if __name__ == "__main__":
    evaluate_retrieval(top_k=5)
