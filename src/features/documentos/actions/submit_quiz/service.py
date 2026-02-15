import sqlite3
from src.core.responses import ApiResponse
from src.core.config import SQLITE_PATH
from .schemas import QuizSubmitIn, QuizSubmitOut

class QuizSubmitService:
    @staticmethod
    def process(data: QuizSubmitIn) -> ApiResponse[QuizSubmitOut]:
        try:
            conn = sqlite3.connect(SQLITE_PATH)
            cursor = conn.cursor()
            
            aciertos = 0
            total = len(data.respuestas)

            for resp in data.respuestas:
                # Obtener la respuesta correcta para comparar
                cursor.execute("SELECT respuesta_correcta FROM quiz_preguntas WHERE id = ? AND quiz_id = ?", (resp.pregunta_id, data.quiz_id))
                row = cursor.fetchone()
                
                if row:
                    correcta = row[0]
                    if resp.respuesta_usuario.upper() == correcta.upper():
                        aciertos += 1
                    
                    # Guardar respuesta del usuario
                    cursor.execute('''
                        UPDATE quiz_preguntas 
                        SET respuesta_usuario = ? 
                        WHERE id = ? AND quiz_id = ?
                    ''', (resp.respuesta_usuario, resp.pregunta_id, data.quiz_id))

            # Actualizar el encabezado del quiz con los aciertos
            cursor.execute('''
                UPDATE quizzes 
                SET aciertos = ?, total_preguntas = ?
                WHERE id = ?
            ''', (aciertos, total, data.quiz_id))

            conn.commit()
            conn.close()

            return ApiResponse(
                success=True,
                message="Quiz evaluado y guardado correctamente",
                data=QuizSubmitOut(aciertos=aciertos, total=total, mensaje=f"Has acertado {aciertos} de {total}!")
            )
        except Exception as e:
            return ApiResponse(
                success=False,
                message="Error al evaluar el quiz",
                error=str(e)
            )
