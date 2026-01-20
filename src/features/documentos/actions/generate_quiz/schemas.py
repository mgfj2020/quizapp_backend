from pydantic import BaseModel
from typing import List, Optional

class QuizGenerateIn(BaseModel):
    documento_id: int
    selected_topic_ids: List[int]

class QuizItem(BaseModel):
    pregunta: str
    opcion_a: str
    opcion_b: str
    opcion_c: str
    opcion_d: str
    respuesta_correcta: str
    explicacion: Optional[str] = None

class QuizGenerateOut(BaseModel):
    documento_id: int
    quiz_id: int
    count: int
