import sqlite3
import redis
import json
import os
from datetime import datetime
from typing import List
from openai import OpenAI
from src.core.responses import ApiResponse
from src.core.config import DB_PATH, REDIS_HOST, REDIS_PORT, REDIS_USERNAME, REDIS_PASSWORD, REDIS_DB
from .schemas import QuizGenerateIn, QuizGenerateOut

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

class QuizGenerateService:
    @staticmethod
    def process(data: QuizGenerateIn) -> ApiResponse[QuizGenerateOut]:
        try:
            if not OPENAI_API_KEY:
                return ApiResponse(success=False, message="OPENAI_API_KEY no configurada", error="Missing API Key")

            # 1. Obtener títulos de los temas seleccionados y nombre del archivo
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            
            # Obtener nombre del archivo
            cursor.execute("SELECT filename FROM documentos WHERE id = ?", (data.documento_id,))
            filename_row = cursor.fetchone()
            if not filename_row:
                conn.close()
                return ApiResponse(success=False, message="Documento no encontrado")
            
            filename = filename_row[0]

            # Obtener títulos de los temas
            placeholders = ', '.join(['?'] * len(data.selected_topic_ids))
            cursor.execute(f"SELECT titulo FROM tabla_contenidos WHERE id IN ({placeholders})", data.selected_topic_ids)
            topics = [row[0] for row in cursor.fetchall()]

            # 2. Buscar fragmentos relacionados en Redis
            r = redis.Redis(
                host=REDIS_HOST,
                port=REDIS_PORT,
                username=REDIS_USERNAME,
                password=REDIS_PASSWORD,
                db=REDIS_DB,
                decode_responses=True
            )

            context_text = ""
            # Buscamos por prefijo de llave en Redis para el archivo
            pattern = f"pdf:{filename}:chunk:*"
            keys = r.keys(pattern)
            
            relevant_chunks = []
            for key in keys:
                chunk_data = r.hgetall(key)
                metadata = json.loads(chunk_data.get("metadata", "{}"))
                chapter = metadata.get("chapter", "")
                sub_chapter = metadata.get("sub_chapter", "")
                
                # Si el fragmento pertenece a uno de los temas seleccionados
                if chapter in topics or sub_chapter in topics:
                    relevant_chunks.append(chunk_data.get("text", ""))

            # Limitar contexto si es muy grande (OpenAI tokens)
            context_text = "\n".join(relevant_chunks)[:10000] 

            if not context_text:
                conn.close()
                return ApiResponse(success=False, message="No se encontró contenido para los temas seleccionados")

            # 3. Llamar a OpenAI para generar 10 preguntas
            client = OpenAI(api_key=OPENAI_API_KEY)
            
            prompt = f"""
            Basado en el siguiente contenido técnico, genera un quiz de 10 preguntas de opción múltiple en español.
            Cada pregunta debe tener 4 opciones (A, B, C, D) y una sola respuesta correcta.
            Incluye una breve explicación de por qué la respuesta es correcta.
            Identifica a qué capítulo y sub-capítulo pertenece la información de la pregunta basándote en el texto.
            
            Contenido:
            {context_text}
            
            Responde ÚNICAMENTE con un objeto JSON siguiendo este formato:
            {{
                "quiz": [
                    {{
                        "pregunta": "...",
                        "opcion_a": "...",
                        "opcion_b": "...",
                        "opcion_c": "...",
                        "opcion_d": "...",
                        "respuesta_correcta": "A/B/C/D",
                        "explicacion": "...",
                        "chapter": "Nombre del Capítulo",
                        "sub_chapter": "Nombre del Sub-capítulo o null"
                    }},
                    ...
                ]
            }}
            """

            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": prompt}],
                response_format={ "type": "json_object" }
            )

            quiz_data = json.loads(response.choices[0].message.content)
            questions = quiz_data.get("quiz", [])

            # 4. Guardar en SQLite
            fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            nombre_quiz = f"Quiz: {filename} ({fecha_actual})"
            
            cursor.execute('''
                INSERT INTO quizzes (documento_id, nombre, fecha_creacion, total_preguntas)
                VALUES (?, ?, ?, ?)
            ''', (data.documento_id, nombre_quiz, fecha_actual, len(questions)))
            
            quiz_id = cursor.lastrowid

            for q in questions:
                cursor.execute('''
                    INSERT INTO quiz_preguntas 
                    (quiz_id, pregunta, opcion_a, opcion_b, opcion_c, opcion_d, respuesta_correcta, explicacion, chapter, sub_chapter)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    quiz_id,
                    q["pregunta"],
                    q["opcion_a"],
                    q["opcion_b"],
                    q["opcion_c"],
                    q["opcion_d"],
                    q["respuesta_correcta"],
                    q.get("explicacion", ""),
                    q.get("chapter", ""),
                    q.get("sub_chapter", "")
                ))

            conn.commit()
            conn.close()

            return ApiResponse(
                success=True,
                message="Quiz generado y guardado correctamente",
                data=QuizGenerateOut(documento_id=data.documento_id, quiz_id=quiz_id, count=len(questions))
            )

        except Exception as e:
            return ApiResponse(
                success=False,
                message="Error al generar el quiz",
                error=str(e)
            )
