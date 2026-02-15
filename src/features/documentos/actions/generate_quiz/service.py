import sqlite3
import json
import os
from datetime import datetime
from typing import List
from concurrent.futures import ThreadPoolExecutor
from openai import OpenAI
from src.core.responses import ApiResponse
from src.core.config import SQLITE_PATH, CHROMA_PATH
from .schemas import QuizGenerateIn, QuizGenerateOut

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

class QuizGenerateService:
    @staticmethod
    def _generate_questions_chunk(client: OpenAI, context: str, count: int, chunk_id: int) -> List[dict]:
        """
        Función auxiliar para generar un lote de preguntas en un hilo separado.
        """
        print(f"🧵 [Hilo {chunk_id}] Iniciando generación de {count} preguntas...")
        prompt = f"""
        Basado en el siguiente contenido técnico, genera un quiz de {count} preguntas de opción múltiple en español.
        Cada pregunta debe tener 4 opciones (A, B, C, D) y una sola respuesta correcta.
        Incluye una breve explicación de por qué la respuesta es correcta.
        Identifica a qué capítulo y sub-capítulo pertenece la información de la pregunta basándote en el texto.
        
        Contenido:
        {context}
        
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
        try:
            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": prompt}],
                response_format={ "type": "json_object" }
            )
            quiz_data = json.loads(response.choices[0].message.content)
            questions = quiz_data.get("quiz", [])
            print(f"✅ [Hilo {chunk_id}] Finalizado. Generadas {len(questions)} preguntas.")
            return questions
        except Exception as e:
            print(f"❌ [Hilo {chunk_id}] Error: {e}")
            return []

    @staticmethod
    def process(data: QuizGenerateIn) -> ApiResponse[QuizGenerateOut]:
        conn = None
        try:
            if not OPENAI_API_KEY:
                return ApiResponse(success=False, message="OPENAI_API_KEY no configurada", error="Missing API Key")

            # 1. Obtener metadatos del documento y rangos de páginas
            conn = sqlite3.connect(SQLITE_PATH)
            cursor = conn.cursor()
            
            cursor.execute("SELECT filename FROM documentos WHERE id = ?", (data.documento_id,))
            filename_row = cursor.fetchone()
            if not filename_row:
                return ApiResponse(success=False, message="Documento no encontrado")
            
            filename = filename_row[0]

            placeholders = ', '.join(['?'] * len(data.selected_topic_ids))
            cursor.execute(f"""
                SELECT pagina_inicio, pagina_fin 
                FROM tabla_contenidos 
                WHERE id IN ({placeholders})
            """, data.selected_topic_ids)
            
            page_ranges = cursor.fetchall()

            # 2. Recuperar contexto de ChromaDB
            context_chunks = []
            try:
                import chromadb
                client_chroma = chromadb.PersistentClient(path=CHROMA_PATH)
                collection = client_chroma.get_collection(name="pdf_documents")
                
                # Recuperar fragmentos filtrando por el archivo
                results = collection.get(where={"source": filename})
                
                if results and results.get("documents"):
                    for text, metadata in zip(results["documents"], results["metadatas"]):
                        page_number = metadata.get("page")
                        if page_number is not None:
                            # Verificar si la página está en los rangos seleccionados
                            for start, end in page_ranges:
                                actual_end = end if end is not None else start
                                if start <= page_number <= actual_end:
                                    context_chunks.append(text)
                                    break
            except Exception as e:
                print(f"⚠️ Error recuperando contexto de ChromaDB: {e}")
            
            context_text = "\n".join(context_chunks)[:15000] 

            if not context_text:
                return ApiResponse(success=False, message="No se encontró contenido para las páginas seleccionadas")

            # 3. GENERACIÓN PARALELA (Hilos)
            # Dividimos la tarea en 2 peticiones de 5 preguntas cada una para reducir latencia
            client_openai = OpenAI(api_key=OPENAI_API_KEY)
            all_questions = []
            
            num_workers = 2
            print(f"🚀 Iniciando generación paralela con {num_workers} hilos...")
            
            with ThreadPoolExecutor(max_workers=num_workers) as executor:
                futures = [
                    executor.submit(QuizGenerateService._generate_questions_chunk, client_openai, context_text, 5, 1),
                    executor.submit(QuizGenerateService._generate_questions_chunk, client_openai, context_text, 5, 2)
                ]
                
                for future in futures:
                    questions = future.result()
                    all_questions.extend(questions)

            print(f"📚 Generación total completada. Total preguntas: {len(all_questions)}")

            if not all_questions:
                return ApiResponse(success=False, message="No se pudieron generar preguntas")

            # 4. Guardar en SQLite (Una sola transacción)
            fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            nombre_quiz = f"Quiz: {filename} ({fecha_actual})"
            
            cursor.execute('''
                INSERT INTO quizzes (documento_id, nombre, fecha_creacion, total_preguntas)
                VALUES (?, ?, ?, ?)
            ''', (data.documento_id, nombre_quiz, fecha_actual, len(all_questions)))
            
            quiz_id = cursor.lastrowid

            # Preparar datos para inserción masiva
            questions_to_insert = []
            for q in all_questions:
                questions_to_insert.append((
                    quiz_id,
                    q.get("pregunta", ""),
                    q.get("opcion_a", ""),
                    q.get("opcion_b", ""),
                    q.get("opcion_c", ""),
                    q.get("opcion_d", ""),
                    q.get("respuesta_correcta", ""),
                    q.get("explicacion", ""),
                    q.get("chapter", ""),
                    q.get("sub_chapter", "")
                ))

            cursor.executemany('''
                INSERT INTO quiz_preguntas 
                (quiz_id, pregunta, opcion_a, opcion_b, opcion_c, opcion_d, respuesta_correcta, explicacion, chapter, sub_chapter)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', questions_to_insert)

            conn.commit()

            return ApiResponse(
                success=True,
                message="Quiz generado exitosamente con multi-threading",
                data=QuizGenerateOut(documento_id=data.documento_id, quiz_id=quiz_id, count=len(all_questions))
            )

        except Exception as e:
            if conn:
                conn.rollback()
            return ApiResponse(
                success=False,
                message="Error al generar el quiz",
                error=str(e)
            )
        finally:
            if conn:
                conn.close()
