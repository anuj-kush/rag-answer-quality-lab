
import sys
import time
from pathlib import Path

import pandas as pd

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

from app.services.retrieval import retrieve_documents
from app.services.llm_service import llm_service

from faithfulness_evaluation import judge_faithfulness, wait_for_quota

RESULTS_FILE = Path(__file__).parent / "results" / "faithfulness_results.csv"

QUESTION = "What is Django and what is it used for?"

def retry_evaluation():
    df = pd.read_csv(RESULTS_FILE)

    matching_rows = df.index[df["question"] == QUESTION].tolist()

    if not matching_rows:
        print("Question not found in results.")
        return

    row_index = matching_rows[0]

    if df.at[row_index, "status"] == "success":
        print("This question has already been evaluated successfully.")
        return

    print("Waiting 30 seconds before retrying...")
    time.sleep(30)

    print("Retrieving Django documents...")
    retrieval = retrieve_documents(QUESTION, top_k=5)

    context = "\n\n".join(
        f"Source: {item.get('source')}\nContent: {item.get('text')}"
        for item in retrieval["results"]
    )

    if not context.strip():
        print("No context retrieved. Retry stopped.")
        return

    print("Generating answer...")
    wait_for_quota()

    answer = llm_service.generate_answer(
        question=QUESTION,
        context=context
    )

    print("Answer:", answer)

    print("Judging faithfulness...")
    judgment = judge_faithfulness(
        question=QUESTION,
        answer=answer,
        context=context
    )

    total = int(judgment["total_claims"])
    supported = int(judgment["supported_claims"])
    unsupported = int(judgment["unsupported_claims"])

    score = supported / total if total > 0 else None

    df.at[row_index, "answer"] = answer
    df.at[row_index, "total_claims"] = total
    df.at[row_index, "supported_claims"] = supported
    df.at[row_index, "unsupported_claims"] = unsupported
    df.at[row_index, "faithfulness_score"] = score
    df.at[row_index, "explanation"] = judgment["explanation"]
    df.at[row_index, "status"] = "success"

    df.to_csv(RESULTS_FILE, index=False)

    successful = df[df["status"] == "success"]
    total_claims = successful["total_claims"].sum()
    supported_claims = successful["supported_claims"].sum()
    unsupported_claims = successful["unsupported_claims"].sum()

    overall_score = (
        supported_claims / total_claims
        if total_claims > 0 else 0
    )

    print("\n===== UPDATED FAITHFULNESS RESULTS =====")
    print("Successful evaluations:", len(successful), "/", len(df))
    print("Total claims:", total_claims)
    print("Supported claims:", supported_claims)
    print("Unsupported claims:", unsupported_claims)
    print(f"Overall faithfulness: {overall_score:.2%}")
    print("Updated file:", RESULTS_FILE)


if __name__ == "__main__":
    retry_evaluation()
