from fastapi import APIRouter
from .actions.upload.router import router as upload_router
from .actions.list.router import router as list_router
from .actions.show.router import router as show_router
from .actions.toc.router import router as toc_router
from .actions.generate_quiz.router import router as generate_quiz_router
from .actions.list_quizzes.router import router as list_quizzes_router
from .actions.submit_quiz.router import router as submit_quiz_router
from .actions.get_quiz_details.router import router as get_quiz_details_router

router = APIRouter()

router.include_router(upload_router)
router.include_router(list_router)
router.include_router(show_router)
router.include_router(toc_router)
router.include_router(generate_quiz_router)
router.include_router(list_quizzes_router)
router.include_router(submit_quiz_router)
router.include_router(get_quiz_details_router)
