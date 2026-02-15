import sqlite3
from src.core.responses import ApiResponse
from src.core.config import SQLITE_PATH
from .schemas import QuizListOut, QuizListItem

class QuizListService:
    @staticmethod
    def process(documento_id: int) -> ApiResponse[QuizListOut]:
        try:
            conn = sqlite3.connect(SQLITE_PATH)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT id, nombre, fecha_creacion, aciertos, total_preguntas
                FROM quizzes
                WHERE documento_id = ?
                ORDER BY fecha_creacion DESC
            ''', (documento_id,))
            
            rows = cursor.fetchall()
            conn.close()

            quizzes = [
                QuizListItem(
                    id=row[0],
                    nombre=row[1],
                    fecha_creacion=row[2],
                    aciertos=row[3],
                    total_preguntas=row[4]
                ) for row in rows
            ]

            return ApiResponse(
                success=True,
                message="Quizzes obtenidos correctamente",
                data=QuizListOut(quizzes=quizzes)
            )
        except Exception as e:
            return ApiResponse(
                success=False,
                message="Error al obtener los quizzes",
                error=str(e)
            )
