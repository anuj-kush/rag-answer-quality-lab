
import json
import sys
from pathlib import Path

import pandas as pd

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

from app.services.retrieval import retrieve_documents

DATASET_PATH = Path(__file__).parent / "test_questions.json"
RESULTS_DIR = Path(__file__).parent / "results"

TOP_K_VALUES = [3, 5, 10]


def run_comparison():
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        questions = json.load(file)

    all_results = []
    summary = []

    for top_k in TOP_K_VALUES:
        print(f"\n===== EVALUATING TOP-K = {top_k} =====")

        hits = 0
        answerable_count = 0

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

            hit = None

            if answerable:
                answerable_count += 1
                hit = any(
                    source in retrieved_sources
                    for source in expected_sources
                )

                if hit:
                    hits += 1

            all_results.append({
                "top_k": top_k,
                "question": question,
                "answerable": answerable,
                "expected_sources": ", ".join(expected_sources),
                "retrieved_sources": ", ".join(retrieved_sources),
                "hit": hit
            })

        hit_rate = (
            hits / answerable_count
            if answerable_count else 0
        )

        summary.append({
            "top_k": top_k,
            "answerable_questions": answerable_count,
            "successful_hits": hits,
            "misses": answerable_count - hits,
            "hit_rate": hit_rate
        })

        print(f"Successful hits: {hits}/{answerable_count}")
        print(f"Hit Rate@{top_k}: {hit_rate:.2%}")

    details_df = pd.DataFrame(all_results)
    summary_df = pd.DataFrame(summary)

    details_df.to_csv(
        RESULTS_DIR / "top_k_detailed_results.csv",
        index=False
    )

    summary_df.to_csv(
        RESULTS_DIR / "top_k_comparison.csv",
        index=False
    )

    print("\n===== TOP-K COMPARISON SUMMARY =====")
    print(
        summary_df.to_string(
            index=False,
            formatters={"hit_rate": "{:.2%}".format}
        )
    )

    print("\nResults saved:")
    print(RESULTS_DIR / "top_k_comparison.csv")
    print(RESULTS_DIR / "top_k_detailed_results.csv")


if __name__ == "__main__":
    run_comparison()
