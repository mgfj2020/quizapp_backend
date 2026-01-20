from fastapi import APIRouter
from src.core.responses import ApiResponse
from .service import QuizGenerateService
from .schemas import QuizGenerateIn, QuizGenerateOut

router = APIRouter()

@router.post("/generate-quiz", response_model=ApiResponse[QuizGenerateOut])
async def generate_quiz(data: QuizGenerateIn):
    return QuizGenerateService.process(data)
