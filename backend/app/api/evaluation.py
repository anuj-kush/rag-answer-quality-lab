
from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

router = APIRouter(prefix="/api/v1/evaluation", tags=["Evaluation"])

RESULTS_DIR = Path(__file__).resolve().parent.parent.parent / "evaluation" / "results"

ALLOWED_FILES = {
    "retrieval_results.csv",
    "faithfulness_results.csv",
    "top_k_comparison.csv",
    "top_k_detailed_results.csv",
    "chunk_size_comparison.csv",
    "chunk_size_detailed_results.csv",
}


@router.get("/results/{filename}")
def download_evaluation_result(filename: str):
    if filename not in ALLOWED_FILES:
        raise HTTPException(status_code=404, detail="Result file not found.")

    file_path = RESULTS_DIR / filename

    if not file_path.is_file():
        raise HTTPException(status_code=404, detail="Result file not found.")

    return FileResponse(
        path=file_path,
        media_type="text/csv",
        filename=filename
    )
