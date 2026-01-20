from pydantic import BaseModel
from typing import List

class QuizAnswerIn(BaseModel):
    pregunta_id: int
    respuesta_usuario: str

class QuizSubmitIn(BaseModel):
    quiz_id: int
    respuestas: List[QuizAnswerIn]

class QuizSubmitOut(BaseModel):
    aciertos: int
    total: int
    mensaje: str
