from fastapi import APIRouter
from src.core.responses import ApiResponse
from .schemas import QuizSubmitIn, QuizSubmitOut
from .service import QuizSubmitService

router = APIRouter()

@router.post("/submit-quiz", response_model=ApiResponse[QuizSubmitOut])
async def submit_quiz(data: QuizSubmitIn):
    return QuizSubmitService.process(data)
