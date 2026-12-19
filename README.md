# RAG Answer Quality Lab

A full-stack Retrieval-Augmented Generation (RAG) application that allows users to upload PDF and TXT documents, ask questions about their content, and receive context-grounded answers using Google Gemini.

The project also evaluates retrieval quality, answer faithfulness, and the system's ability to handle questions that cannot be answered from the available documents.

## Features

- Upload PDF and TXT documents.
- Extract and split documents into overlapping text chunks.
- Generate embeddings using Sentence Transformers.
- Store and retrieve document embeddings using ChromaDB.
- Ask questions using a RAG-based pipeline.
- Generate answers using Google Gemini.
- Display retrieved sources and similarity scores.
- Abstain when answers are not available in the knowledge base.
- View previously indexed documents after refreshing the browser.
- Evaluate retrieval hit rate and answer faithfulness.
- Download evaluation results as CSV files.

## Technology Stack

Backend
- Python 3.11
- FastAPI
- ChromaDB
- Sentence Transformers
- Google Gemini API
- PyPDF

Frontend
- React
- Vite
- JavaScript
- Axios
- Lucide React

Evaluation and Testing
- Python
- Pandas
- Pytest
- HTTPX

## Project Structure

```text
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
│   │   ├── results/
│   │   ├── test_questions.json
│   │   └── FINAL_EVALUATION_REPORT.md
│   │
│   ├── tests/
│   ├── .env
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   └── App.css
│   ├── package.json
│   └── index.html
│
└── README.md
```

## System Architecture

1. User uploads a PDF or TXT document through the React frontend.
2. FastAPI receives the uploaded document.
3. The backend extracts text and divides it into chunks.
4. Sentence Transformers generates embeddings.
5. ChromaDB stores the document chunks and their metadata.
6. User submits a question through the chat interface.
7. The question is converted into an embedding.
8. ChromaDB retrieves the most relevant document chunks.
9. Retrieved context is passed to Google Gemini.
10. Gemini generates an answer based on the provided context.
11. The frontend displays the answer and retrieved sources.

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd rag-answer-quality-lab
```

### 2. Backend setup

```bash
cd backend
python -m venv .venv
```

Activate the virtual environment on Windows:

```bash
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

Create a `.env` file inside the backend folder:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-2.5-flash
```

Never commit your actual API key to GitHub.

### 4. Run the backend

```bash
uvicorn app.main:app --reload
```

Backend URL:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

### 5. Frontend setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend URL:

```text
http://localhost:5173
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Welcome message |
| GET | `/api/v1/health` | Backend health check |
| POST | `/upload` | Upload and process a document |
| GET | `/documents` | List indexed documents |
| POST | `/api/v1/chat/retrieve` | Retrieve relevant chunks |
| POST | `/api/v1/chat/ask` | Generate a RAG answer |
| GET | `/api/v1/evaluation/results/{filename}` | Download evaluation CSV |

## Evaluation Results

The project was evaluated using 20 sample documents, 20 answerable questions, and 5 unanswerable questions.

| Evaluation Metric | Result |
|---|---:|
| Hit Rate@3 | 100% |
| Hit Rate@5 | 100% |
| Hit Rate@10 | 100% |
| Faithfulness | 100% |
| Abstention Accuracy | 100% |
| Backend Unit Tests | 11/11 passed |

Faithfulness methodology: 19 successful automated evaluations and one manually reviewed Django response. The combined reviewed result was 56 of 56 claims supported.

### Chunk Size Experiment

| Chunk Size | Total Chunks | Hit Rate |
|---|---:|---:|
| 20 words | 39 | 100% |
| 30 words | 21 | 100% |
| 50 words | 20 | 100% |

These results apply to the tested sample dataset and do not guarantee the same performance on larger or different document collections.

## Running Tests

From the backend directory:

```bash
python -m pytest tests -v
```

## Evaluation Files

Evaluation outputs are available in:

```text
backend/evaluation/results/
```

The results include retrieval evaluation, faithfulness evaluation, top-K comparison, and chunk-size comparison CSV files.

## Limitations

- The evaluation dataset is relatively small and uses sample technical documents.
- Gemini API availability and rate limits can affect answer generation and automated evaluation.
- Similarity scores indicate retrieval relevance, not guaranteed answer correctness.
- Faithfulness results include one manual review because of a Gemini API availability error.
- Further testing with larger and more diverse document collections is needed.

## Future Improvements

- Support additional document formats.
- Improve retrieval with reranking.
- Add configurable chunking strategies.
- Introduce stronger automated answer-quality evaluation.
- Add document deletion and management features.
- Improve handling of low-relevance retrieval results.

## Author

Anuj Kushwaha

Developed as a RAG application project to explore document processing, vector search, LLM-based question answering, and evaluation of retrieval quality.