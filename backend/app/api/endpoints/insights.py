"""AI insights endpoint."""

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from app.models.schemas import ErrorResponse
from app.services.ai_service import get_insight

router = APIRouter()


class InsightResponse(BaseModel):
    insight_type: str
    insight_text: str
    cached: bool
    model: str


@router.post(
    "/{session_id}",
    response_model=InsightResponse,
    responses={
        404: {"model": ErrorResponse, "description": "Session not found"},
        503: {"model": ErrorResponse, "description": "AI service unavailable"},
    },
)
async def generate_insight(session_id: str) -> InsightResponse:
    """
    Generate an AI-powered production analysis for the uploaded dataset.

    Results are cached per session — subsequent calls return instantly
    from the database without calling the AI API.
    """
    try:
        result = await get_insight(session_id)
        return InsightResponse(**result)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"AI service error: {str(e)}",
        )
