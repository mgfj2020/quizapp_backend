from pydantic import BaseModel
from typing import List, Optional

class QuestionDetail(BaseModel):
    id: int
    pregunta: str
    opcion_a: str
    opcion_b: str
    opcion_c: str
    opcion_d: str
    respuesta_correcta: str
    respuesta_usuario: Optional[str]
    explicacion: Optional[str]
    chapter: Optional[str]
    sub_chapter: Optional[str]

class QuizDetailOut(BaseModel):
    id: int
    nombre: str
    fecha_creacion: str
    aciertos: int
    total_preguntas: int
    preguntas: List[QuestionDetail]
