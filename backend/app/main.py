from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI
from app.api.evaluation import router as evaluation_router
from app.api.documents import router as document_router
from app.api.chat import router as chat_router


app = FastAPI(
    title="RAG Answer Quality Lab",
    description="RAG application with answer quality evaluation.",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(document_router)
app.include_router(chat_router)
app.include_router(evaluation_router)

@app.get("/")
def home():
    return {
        "message": "Welcome to RAG Answer Quality Lab"
    }


@app.get("/api/v1/health")
def health_check():
    return {
        "status": "healthy",
        "application": "RAG Answer Quality Lab"
    }
