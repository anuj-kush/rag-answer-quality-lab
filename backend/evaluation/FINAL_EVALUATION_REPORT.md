
# RAG Answer Quality Lab – Evaluation Report

## 1. Project Overview

The project implements a Retrieval-Augmented Generation (RAG) system using FastAPI, ChromaDB, Sentence Transformers, and Gemini.

The evaluation measures retrieval performance, answer faithfulness, and the system's ability to handle unanswerable questions.

## 2. Evaluation Dataset

- Documents: 20 TXT documents
- Answerable questions: 20
- Unanswerable questions: 5
- Embedding model: all-MiniLM-L6-v2
- Vector database: ChromaDB
- LLM: Gemini 2.5 Flash

## 3. Retrieval Evaluation

| Metric | Result |
|---|---:|
| Hit Rate@3 | 100% (20/20) |
| Hit Rate@5 | 100% (20/20) |
| Hit Rate@10 | 100% (20/20) |

All 20 answerable questions retrieved their expected source document within the top 3, 5, and 10 results.

## 4. Faithfulness Evaluation

The automated LLM judge successfully evaluated 19 questions.

| Metric | Result |
|---|---:|
| Automated questions evaluated | 19/20 |
| Automated factual claims | 50 |
| Supported claims | 50 |
| Unsupported claims | 0 |
| Automated faithfulness | 100% |

The Django question could not be evaluated automatically because Gemini returned a 503 UNAVAILABLE error. Its generated answer was manually reviewed: all 6 factual claims were supported by the source document.

Including the manual review:
- Total questions reviewed: 20
- Total claims reviewed: 56
- Supported claims: 56
- Unsupported claims: 0
- Combined reviewed faithfulness: 100%

Note: The combined result includes one manual review and is not entirely automated.

## 5. Unanswerable Question Evaluation

| Metric | Result |
|---|---:|
| Unanswerable questions | 5 |
| Correct abstentions | 5 |
| Abstention accuracy | 100% |

The system returned an abstention response for all five unanswerable questions instead of generating unsupported answers.

## 6. Chunk Size Experiment

| Chunk Size | Overlap | Total Chunks | Hit Rate@5 |
|---:|---:|---:|---:|
| 20 | 5 | 39 | 100% |
| 30 | 5 | 21 | 100% |
| 50 | 10 | 20 | 100% |

All three configurations achieved the same retrieval hit rate on this dataset. The 50-word configuration generated the fewest chunks, but this small experiment does not establish that it is universally the best configuration.

## 7. Automated Testing

- Total unit tests: 11
- Passed: 11
- Failed: 0

Tests cover text chunking, invalid inputs, document insertion, searching, deletion, and vector-store validation.

## 8. Limitations and Failure Analysis

1. Gemini occasionally returned 503 UNAVAILABLE errors because of high model demand.
2. The Django faithfulness evaluation required manual review after the automated judge failed.
3. The dataset contains only 20 short documents, so results may not generalize to larger or more complex document collections.
4. ChromaDB returns nearest-neighbor results even for unrelated questions. A similarity threshold or confidence-based rejection mechanism could improve retrieval behavior.
5. The LLM-based faithfulness judge may not always provide perfect assessments. Human review is useful for validating important results.

## 9. Conclusion

The system achieved 100% retrieval hit rate across the tested top-K configurations and 100% abstention accuracy on five unanswerable questions.

All 56 reviewed factual claims were supported by the retrieved context, including six claims verified manually.

All 11 unit tests passed.

These results demonstrate promising performance on the current evaluation dataset. Further testing with larger, more diverse documents and questions is needed before drawing broader conclusions.
