# RAG Answer Quality Lab – Failure Analysis

## 1. Objective

This report examines the strengths and limitations of the RAG application by reviewing successful and unsuccessful question-answering scenarios.

## 2. Successful Example

Question: What architecture does Django follow?

Expected Answer: Django follows the Model-View-Template (MVT) architecture.

Actual Answer: Django follows the Model-View-Template architecture.

Retrieved Source: django.txt

Observation: The system retrieved the relevant Django document and generated an answer supported by the retrieved context.

Why it worked:
- The document contained the required information.
- The embedding model represented the question and document content effectively.
- ChromaDB retrieved the relevant document chunk.
- Gemini generated an answer consistent with the retrieved context.

## 3. Unsuccessful Example

Question: What is the capital of Japan?

Expected Answer: The system should indicate that the answer is unavailable in the provided documents.

Actual Answer: I could not find the answer in the provided documents.

Observation: The system correctly abstained instead of generating an unsupported answer.

Limitation observed:
- The retrieval system still returned unrelated document chunks.
- These chunks had low similarity scores.
- The system could benefit from a calibrated relevance threshold to filter weak retrieval results.

This is a retrieval-quality limitation rather than an incorrect generated answer.

## 4. Root Cause Analysis

The RAG pipeline depends on the quality and coverage of the indexed documents.

When a question is outside the knowledge base:
- Vector search can still return the nearest available chunks.
- The nearest chunks may not be relevant to the question.
- A retrieval threshold or reranking mechanism could improve source selection.

## 5. Improvements

- Introduce a similarity threshold based on validation experiments.
- Experiment with reranking retrieved chunks.
- Expand the evaluation dataset.
- Test with longer and more diverse documents.
- Improve evaluation using human-reviewed answers and automated checks.

## 6. Conclusion

The application successfully retrieves relevant information and generates context-grounded answers for the tested questions. It also demonstrates the ability to abstain when the requested information is unavailable.

However, retrieval relevance and evaluation reliability can be improved through larger datasets, threshold calibration, and further testing.