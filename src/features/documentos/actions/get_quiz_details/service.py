import sqlite3
from src.core.responses import ApiResponse
from src.core.config import SQLITE_PATH
from .schemas import QuizDetailOut, QuestionDetail

class QuizDetailService:
    @staticmethod
    def process(quiz_id: int) -> ApiResponse[QuizDetailOut]:
        try:
            conn = sqlite3.connect(SQLITE_PATH)
            cursor = conn.cursor()
            
            # Obtener encabezado del quiz
            cursor.execute('''
                SELECT id, nombre, fecha_creacion, aciertos, total_preguntas
                FROM quizzes
                WHERE id = ?
            ''', (quiz_id,))
            
            quiz_row = cursor.fetchone()
            if not quiz_row:
                conn.close()
                return ApiResponse(success=False, message="Quiz no encontrado")
            
            # Obtener preguntas
            cursor.execute('''
                SELECT id, pregunta, opcion_a, opcion_b, opcion_c, opcion_d, 
                       respuesta_correcta, respuesta_usuario, explicacion, chapter, sub_chapter
                FROM quiz_preguntas
                WHERE quiz_id = ?
            ''', (quiz_id,))
            
            rows = cursor.fetchall()
            conn.close()

            preguntas = [
                QuestionDetail(
                    id=row[0],
                    pregunta=row[1],
                    opcion_a=row[2],
                    opcion_b=row[3],
                    opcion_c=row[4],
                    opcion_d=row[5],
                    respuesta_correcta=row[6],
                    respuesta_usuario=row[7],
                    explicacion=row[8],
                    chapter=row[9],
                    sub_chapter=row[10]
                ) for row in rows
            ]

            return ApiResponse(
                success=True,
                message="Detalles del quiz obtenidos correctamente",
                data=QuizDetailOut(
                    id=quiz_row[0],
                    nombre=quiz_row[1],
                    fecha_creacion=quiz_row[2],
                    aciertos=quiz_row[3],
                    total_preguntas=quiz_row[4],
                    preguntas=preguntas
                )
            )
        except Exception as e:
            return ApiResponse(
                success=False,
                message="Error al obtener los detalles del quiz",
                error=str(e)
            )
