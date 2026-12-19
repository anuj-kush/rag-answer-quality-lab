
from fastapi import APIRouter, HTTPException

from app.schemas.chat import RetrievalRequest
from app.services.retrieval import retrieve_documents
from app.services.rag_service import generate_rag_answer

router = APIRouter(prefix="/api/v1/chat", tags=["Chat"])


@router.post("/retrieve")
def retrieve(request: RetrievalRequest):
    try:
        result = retrieve_documents(
            question=request.question,
            top_k=request.top_k
        )
        return {
            "message": "Retrieval completed successfully.",
            **result
        }
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.post("/ask")
def ask_question(request: RetrievalRequest):
    try:
        result = generate_rag_answer(
            question=request.question,
            top_k=request.top_k
        )

        return {
            "message": "Answer generated successfully.",
            **result
        }

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
