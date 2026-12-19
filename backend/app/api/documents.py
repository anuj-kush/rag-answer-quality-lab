
from fastapi import APIRouter, UploadFile, File, HTTPException

from app.services.ingestion import process_document
from app.services.vector_store import vector_store
from app.config import MAX_UPLOAD_SIZE_MB

router = APIRouter()


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """Upload and process a PDF or TXT document."""

    try:
        max_bytes = MAX_UPLOAD_SIZE_MB * 1024 * 1024
        file_content = await file.read(max_bytes + 1)

        if len(file_content) > max_bytes:
            raise HTTPException(
                status_code=413,
                detail=f"Maximum file size is {MAX_UPLOAD_SIZE_MB} MB."
            )

        result = process_document(
            filename=file.filename or "",
            file_content=file_content
        )

        return {
            "success": True,
            "message": "Document uploaded and processed successfully.",
            "document": result
        }

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    finally:
        await file.close()


@router.get("/documents")
def get_documents():
    """Return all documents currently indexed in ChromaDB."""

    try:
        documents = vector_store.list_documents()

        return {
            "total_documents": len(documents),
            "documents": documents
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Could not retrieve documents: {str(error)}"
        )
