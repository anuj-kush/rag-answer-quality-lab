
import json
import sys
import time
from pathlib import Path

import pandas as pd

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

from app.services.retrieval import retrieve_documents
from app.services.llm_service import llm_service

DATASET_PATH = Path(__file__).parent / "test_questions.json"
RESULTS_DIR = Path(__file__).parent / "results"

TOP_K = 5
REQUEST_INTERVAL = 13  # Helps stay within typical free-tier rate limits.

last_request_time = 0


def wait_for_quota():
    global last_request_time

    elapsed = time.monotonic() - last_request_time
    remaining = REQUEST_INTERVAL - elapsed

    if remaining > 0:
        time.sleep(remaining)

    last_request_time = time.monotonic()


def judge_faithfulness(question, answer, context):
    prompt = f"""
You are an independent evaluator checking answer faithfulness.

Compare the answer ONLY against the provided retrieved context.

Question:
{question}

Retrieved context:
{context}

Generated answer:
{answer}

Instructions:
1. Break the generated answer into individual factual claims.
2. Count how many factual claims are fully supported by the context.
3. Count how many factual claims are unsupported or contradicted.
4. Do not use outside knowledge.
5. Do not treat the question itself as evidence.
6. If the answer says it cannot find the answer, report zero claims.

Return ONLY valid JSON in this exact format:
{{
    "total_claims": 0,
    "supported_claims": 0,
    "unsupported_claims": 0,
    "explanation": "Short explanation"
}}

The total must equal supported plus unsupported claims.
"""

    wait_for_quota()

    response = llm_service.client.models.generate_content(
        model=llm_service.model,
        contents=prompt,
        config={"response_mime_type": "application/json"}
    )

    response_text = response.text or ""

    # Extract JSON even if the model adds surrounding text.
    start = response_text.find("{")
    end = response_text.rfind("}")

    if start == -1 or end == -1:
        raise ValueError("Judge did not return valid JSON.")

    result = json.loads(response_text[start:end + 1])

    total = int(result["total_claims"])
    supported = int(result["supported_claims"])
    unsupported = int(result["unsupported_claims"])

    if total < 0 or supported < 0 or unsupported < 0:
        raise ValueError("Judge returned negative claim counts.")

    if total != supported + unsupported:
        raise ValueError("Judge returned inconsistent claim counts.")

    return result


def evaluate_faithfulness():
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        questions = json.load(file)

    answerable_questions = [
        item for item in questions if item["answerable"]
    ]

    evaluation_results = []

    total_claims = 0
    supported_claims = 0

    print("\n===== FAITHFULNESS EVALUATION =====\n")

    for index, item in enumerate(answerable_questions, start=1):
        question = item["question"]

        print(
            f"[{index}/{len(answerable_questions)}] Evaluating: {question}",
            flush=True
        )

        try:
            # 1. Retrieve relevant document chunks.
            retrieval = retrieve_documents(question, top_k=TOP_K)
            retrieved_chunks = retrieval["results"]

            context = "\n\n".join(
                f"Source: {chunk.get('source')}\n"
                f"Content: {chunk.get('text')}"
                for chunk in retrieved_chunks
            )

            # 2. Generate the answer using retrieved context.
            if not context.strip():
                answer = "I could not find the answer in the provided documents."
            else:
                wait_for_quota()
                answer = llm_service.generate_answer(
                    question=question,
                    context=context
                )

            # 3. Ask Gemini to judge the answer against the context.
            if answer.strip() == "I could not find the answer in the provided documents.":
                judgment = {
                    "total_claims": 0,
                    "supported_claims": 0,
                    "unsupported_claims": 0,
                    "explanation": "The system abstained."
                }
                score = None
            else:
                judgment = judge_faithfulness(
                    question=question,
                    answer=answer,
                    context=context
                )

                claims = int(judgment["total_claims"])
                supported = int(judgment["supported_claims"])

                score = supported / claims if claims > 0 else None

                total_claims += claims
                supported_claims += supported

            evaluation_results.append({
                "question": question,
                "answer": answer,
                "total_claims": judgment["total_claims"],
                "supported_claims": judgment["supported_claims"],
                "unsupported_claims": judgment["unsupported_claims"],
                "faithfulness_score": score,
                "explanation": judgment["explanation"],
                "status": "success"
            })

            print("Answer:", answer)
            print("Judgment:", judgment)
            print(
                "Faithfulness:",
                f"{score:.2%}" if score is not None else "Not scored"
            )
            print("-" * 70)

        except Exception as error:
            print("Evaluation error:", str(error))

            evaluation_results.append({
                "question": question,
                "answer": "",
                "total_claims": 0,
                "supported_claims": 0,
                "unsupported_claims": 0,
                "faithfulness_score": None,
                "explanation": str(error),
                "status": "error"
            })

    # 4. Calculate overall claim-level faithfulness.
    overall_score = (
        supported_claims / total_claims
        if total_claims > 0
        else 0
    )

    df = pd.DataFrame(evaluation_results)

    output_file = RESULTS_DIR / "faithfulness_results.csv"
    df.to_csv(output_file, index=False)

    print("\n===== FINAL FAITHFULNESS RESULTS =====")
    print("Questions evaluated:", len(answerable_questions))
    print("Successful evaluations:", sum(
        row["status"] == "success" for row in evaluation_results
    ))
    print("Total factual claims:", total_claims)
    print("Supported claims:", supported_claims)
    print("Unsupported claims:", total_claims - supported_claims)
    print(f"Overall Faithfulness: {overall_score:.2%}")
    print("Results saved to:", output_file)


if __name__ == "__main__":
    evaluate_faithfulness()
