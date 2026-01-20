from pydantic import BaseModel
from typing import List

class QuizListItem(BaseModel):
    id: int
    nombre: str
    fecha_creacion: str
    aciertos: int
    total_preguntas: int

class QuizListOut(BaseModel):
    quizzes: List[QuizListItem]
