# RAG Answer Quality Lab

A full-stack Retrieval-Augmented Generation (RAG) application that allows users to upload PDF and TXT documents, ask questions about their content, and receive context-grounded answers using Google Gemini.

The project also includes an evaluation harness to measure retrieval quality, answer faithfulness, and the system's ability to handle questions that cannot be answered using the available documents.

## Features

- Upload PDF and TXT documents.
- Extract text and split documents into overlapping chunks.
- Generate embeddings using Sentence Transformers.
- Store and retrieve document embeddings using ChromaDB.
- Ask questions through a RAG-based question-answering pipeline.
- Generate context-grounded answers using Google Gemini.
- Display retrieved sources and similarity scores.
- Abstain when answers are not available in the knowledge base.
- View previously indexed documents after refreshing the browser.
- Evaluate retrieval hit rate and answer faithfulness.
- Download evaluation results as CSV files.

## Technology Stack

### Backend
- Python 3.11
- FastAPI
- ChromaDB
- Sentence Transformers
- Google Gemini API
- PyPDF

### Frontend
- React
- Vite
- JavaScript
- Axios
- Lucide React

### Evaluation and Testing
- Python
- Pandas
- Pytest
- HTTPX

## System Architecture

The application follows a document-based RAG pipeline:

1. The user uploads a PDF or TXT document through the React frontend.
2. FastAPI receives the uploaded document.
3. The backend extracts the text and divides it into overlapping chunks.
4. Sentence Transformers generates embeddings for the chunks.
5. ChromaDB stores the embeddings along with document metadata.
6. The user submits a question through the chat interface.
7. The question is converted into an embedding.
8. ChromaDB retrieves the most relevant document chunks.
9. The retrieved context is passed to Google Gemini.
10. Gemini generates an answer grounded in the retrieved context.
11. The frontend displays the answer, retrieved sources, and similarity scores.

When the available documents do not contain sufficient information, the application returns an abstention response instead of generating an unsupported answer.

## Project Structure

text
rag-answer-quality-lab/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── services/
│   │   ├── schemas/
│   │   ├── config.py
│   │   ├── database.py
│   │   └── main.py
│   │
│   ├── evaluation/
│   │   ├── sample_documents/
│   │   ├── test_questions.json
│   │   ├── FINAL_EVALUATION_REPORT.md
│   │   └── evaluation scripts
│   │
│   ├── tests/
│   ├── requirements.txt
│   └── .gitignore
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   └── App.css
│   ├── package.json
│   └── index.html
│
├── FAILURE_ANALYSIS.md
├── .gitignore
└── README.md


Runtime files, uploaded documents, generated evaluation outputs, virtual environments, and API keys are excluded from version control.

## Installation and Setup

### Prerequisites

- Python 3.11
- Node.js and npm
- Google Gemini API key

### 1. Clone the repository


git clone https://github.com/anuj-kush/rag-answer-quality-lab
cd rag-answer-quality-lab


### 2. Set up the backend

Open a terminal in the project directory:


cd backend
python -m venv .venv


Activate the virtual environment on Windows:

cmd
.venv\Scripts\activate


Install dependencies:


pip install -r requirements.txt


### 3. Configure environment variables

Create a .envfile inside the backenddirectory:

env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-2.5-flash


Replace your_gemini_api_keywith your own Google Gemini API key.

Important: Never commit your actual API key or .envfile to GitHub.

### 4. Start the backend server

From the backenddirectory:


uvicorn app.main:app --reload


Backend URL:

http://127.0.0.1:8000

API documentation:

http://127.0.0.1:8000/docs

### 5. Set up and start the frontend

Open another terminal from the project root:


cd frontend
npm install
npm run dev


Frontend URL:

http://localhost:5173

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /| Welcome message |
| GET | /api/v1/health| Backend health check |
| POST | /upload| Upload and process a document |
| GET | /documents| List indexed documents |
| POST | /api/v1/chat/retrieve| Retrieve relevant chunks |
| POST | /api/v1/chat/ask| Generate a RAG answer |
| GET | /api/v1/evaluation/results/{filename}| Download evaluation CSV |

## Evaluation Methodology

The evaluation was performed using:

- 20 sample technical documents.
- 20 answerable questions.
- 5 unanswerable questions.

The evaluation focuses on three main areas:

1. Retrieval Hit Rate

Measures whether the expected relevant document appears among the top K retrieved results.

2. Answer Faithfulness

Checks whether claims made in the generated answer are supported by the retrieved document context.

3. Abstention Accuracy

Checks whether the application correctly declines to answer questions that cannot be answered using the available documents.

## Evaluation Results

| Evaluation Metric | Result |
|---|---:|
| Hit Rate@3 | 100% |
| Hit Rate@5 | 100% |
| Hit Rate@10 | 100% |
| Faithfulness | 100% |
| Abstention Accuracy | 100% |
| Backend Unit Tests | 11/11 passed |

### Faithfulness Evaluation Details

The faithfulness evaluation included 19 successful automated evaluations and one Django response that was manually reviewed because of a Gemini API availability error.

The combined reviewed result was 56 out of 56 claims supported by the retrieved context.

These results reflect the tested sample dataset and should not be interpreted as a guarantee of performance on larger or different document collections.

## Chunk Size Experiment

Different chunk sizes were tested to understand their effect on retrieval performance.

| Chunk Size | Total Chunks | Hit Rate |
|---|---:|---:|
| 20 words | 39 | 100% |
| 30 words | 21 | 100% |
| 50 words | 20 | 100% |

All three configurations achieved the same hit rate on this small evaluation dataset. Therefore, the experiment did not establish one universally best chunk size.

## Running Tests

From the backend directory:


python -m pytest tests -v


The backend unit test result was 11/11 passed.

## Evaluation Files

Evaluation scripts and sample datasets are available in:


backend/evaluation/


The directory includes:

- Retrieval evaluation
- Faithfulness evaluation
- Chunk-size comparison
- Top-K comparison
- Sample technical documents
- Test questions
- Final evaluation report

Generated CSV results are runtime outputs and are not included in the Git repository.

## Failure Analysis

One important failure case involved the question:

"What is the capital of Japan?"

The knowledge base contained technical documents rather than geographical information.

The retriever returned irrelevant technical document chunks with low similarity scores. However, the answer-generation stage correctly abstained instead of inventing an answer.

This demonstrated that retrieval and answer generation can fail independently: the retriever returned irrelevant context, while the answer-generation stage handled the unsupported question safely.

A proposed next experiment is to evaluate different similarity thresholds against answerable and unanswerable questions. The goal is to reduce irrelevant retrieval while preserving relevant source recall.

For more details, see [FAILURE_ANALYSIS.md](FAILURE_ANALYSIS.md).

## Limitations

- The evaluation dataset is relatively small and uses sample technical documents.
- Gemini API availability and rate limits can affect answer generation and automated evaluation.
- Similarity scores indicate retrieval relevance, not guaranteed answer correctness.
- Faithfulness results include one manual review because of a Gemini API availability error.
- Further testing with larger and more diverse document collections is required.

## Future Improvements

- Support additional document formats.
- Improve retrieval using reranking.
- Add configurable chunking strategies.
- Introduce stronger automated answer-quality evaluation.
- Add document deletion and management features.
- Improve handling of low-relevance retrieval results.
- Expand evaluation using larger and more diverse datasets.

## Author

Anuj Kushwaha

Developed as a RAG application project to explore document processing, vector search, LLM-based question answering, and evaluation of retrieval quality and answer faithfulness.
