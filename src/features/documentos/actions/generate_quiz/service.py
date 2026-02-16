import sqlite3
import json
import os
from datetime import datetime
from typing import List, Dict
from concurrent.futures import ThreadPoolExecutor
from openai import OpenAI
from src.core.responses import ApiResponse
from src.core.config import SQLITE_PATH, CHROMA_PATH
from .schemas import QuizGenerateIn, QuizGenerateOut

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

class QuizGenerateService:
    @staticmethod
    def _generate_questions_chunk(
        client: OpenAI, 
        context: str, 
        count: int, 
        chunk_id: int, 
        topics_info: str,
        history_info: str
    ) -> List[dict]:
        """
        Función auxiliar para generar un lote de preguntas en un hilo separado.
        """
        print(f"🧵 [Hilo {chunk_id}] Iniciando generación de {count} preguntas...")
        
        prompt = f"""
        Eres un experto en pedagogía y evaluación técnica.
        Basado en el contenido técnico proporcionado, genera un quiz de {count} preguntas de opción múltiple en español.

        LISTADO DE TEMAS DISPONIBLES (Usa el ID exacto para clasificar cada pregunta):
        {topics_info}

        HISTORIAL DE DESEMPEÑO DEL USUARIO:
        {history_info}

        GUÍA DE GENERACIÓN:
        1. REFUERZO: Si el historial muestra preguntas "INCORRECTAS", genera nuevas preguntas sobre esos mismos temas o conceptos para reforzar el aprendizaje, pero no repitas el texto exacto de la pregunta anterior.
        2. EVOLUCIÓN: Si el historial muestra preguntas "CORRECTAS", genera preguntas sobre esos temas pero formuladas de manera diferente, aumentando ligeramente la complejidad o abordando otro ángulo del mismo concepto. No repitas preguntas ya acertadas.
        3. EXPLORACIÓN: Si no hay historial para un tema, genera preguntas equilibradas sobre el contenido.

        REQUISITOS TÉCNICOS:
        - Cada pregunta debe tener 4 opciones (A, B, C, D) y una sola respuesta correcta.
        - Incluye una breve explicación pedagógica.
        - Identifica el 'topic_id' de la lista proporcionada.

        CONTENIDO TÉCNICO:
        {context}
        
        Responde ÚNICAMENTE con un objeto JSON siguiendo este formato:
        {{
            "quiz": [
                {{
                    "topic_id": 123,
                    "pregunta": "...",
                    "opcion_a": "...",
                    "opcion_b": "...",
                    "opcion_c": "...",
                    "opcion_d": "...",
                    "respuesta_correcta": "A/B/C/D",
                    "explicacion": "...",
                    "chapter": "Nombre del Capítulo",
                    "sub_chapter": "Nombre del Sub-capítulo"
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

            conn = sqlite3.connect(SQLITE_PATH)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # 1. Obtener metadatos y temas
            cursor.execute("SELECT filename FROM documentos WHERE id = ?", (data.documento_id,))
            filename_row = cursor.fetchone()
            if not filename_row:
                return ApiResponse(success=False, message="Documento no encontrado")
            filename = filename_row["filename"]

            placeholders = ', '.join(['?'] * len(data.selected_topic_ids))
            cursor.execute(f"""
                SELECT id, titulo, pagina_inicio, pagina_fin 
                FROM tabla_contenidos 
                WHERE id IN ({placeholders})
            """, data.selected_topic_ids)
            topics = cursor.fetchall()
            
            topics_info = "\n".join([f"- ID {t['id']}: {t['titulo']}" for t in topics])
            page_ranges = [(t['pagina_inicio'], t['pagina_fin']) for t in topics]

            # 2. Buscar historial de preguntas para estos temas
            # Buscamos preguntas previas de estos temas y su resultado
            cursor.execute(f"""
                SELECT p.pregunta, p.respuesta_correcta, p.respuesta_usuario, t.titulo as tema
                FROM quiz_preguntas p
                JOIN tabla_contenidos t ON p.tema_id = t.id
                WHERE p.tema_id IN ({placeholders})
                LIMIT 20
            """, data.selected_topic_ids)
            history_rows = cursor.fetchall()
            
            correct_questions = []
            incorrect_questions = []
            
            for h in history_rows:
                q_text = f"Pregunta: {h['pregunta']} (Tema: {h['tema']})"
                if h['respuesta_usuario'] == h['respuesta_correcta']:
                    correct_questions.append(q_text)
                else:
                    incorrect_questions.append(q_text)

            history_info = "PREGUNTAS CORRECTAS (EVITAR REPETIR):\n" + ("\n".join(correct_questions) if correct_questions else "Ninguna")
            history_info += "\n\nPREGUNTAS INCORRECTAS (REFORZAR CONCEPTOS SIMILARES):\n" + ("\n".join(incorrect_questions) if incorrect_questions else "Ninguna")

            # 3. Recuperar contexto de ChromaDB
            context_chunks = []
            try:
                import chromadb
                client_chroma = chromadb.PersistentClient(path=CHROMA_PATH)
                collection = client_chroma.get_collection(name="pdf_documents")
                results = collection.get(where={"source": filename})
                
                if results and results.get("documents"):
                    for text, metadata in zip(results["documents"], results["metadatas"]):
                        page_number = metadata.get("page")
                        if page_number is not None:
                            for start, end in page_ranges:
                                actual_end = end if end is not None else start
                                if start <= page_number <= actual_end:
                                    context_chunks.append(text)
                                    break
            except Exception as e:
                print(f"⚠️ Error ChromaDB: {e}")
            
            context_text = "\n".join(context_chunks)[:15000] 
            if not context_text:
                return ApiResponse(success=False, message="No se encontró contenido")

            # 4. Generación paralela
            client_openai = OpenAI(api_key=OPENAI_API_KEY)
            all_questions = []
            num_workers = 2
            
            with ThreadPoolExecutor(max_workers=num_workers) as executor:
                futures = [
                    executor.submit(QuizGenerateService._generate_questions_chunk, client_openai, context_text, 5, i+1, topics_info, history_info)
                    for i in range(num_workers)
                ]
                for future in futures:
                    all_questions.extend(future.result())

            if not all_questions:
                return ApiResponse(success=False, message="No se pudieron generar preguntas")

            # 5. Guardar resultados
            fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            nombre_quiz = f"Quiz Adaptativo: {filename} ({fecha_actual})"
            
            cursor.execute('''
                INSERT INTO quizzes (documento_id, nombre, fecha_creacion, total_preguntas)
                VALUES (?, ?, ?, ?)
            ''', (data.documento_id, nombre_quiz, fecha_actual, len(all_questions)))
            quiz_id = cursor.lastrowid

            # Guardar relación de temas
            for t_id in data.selected_topic_ids:
                cursor.execute("INSERT OR IGNORE INTO quiz_temas (quiz_id, tema_id) VALUES (?, ?)", (quiz_id, t_id))

            # Guardar preguntas con su tema_id respectivo
            questions_to_insert = []
            for q in all_questions:
                t_id = q.get("topic_id")
                # Validar que el topic_id retornado esté entre los seleccionados
                if t_id not in data.selected_topic_ids:
                    t_id = data.selected_topic_ids[0] # Fallback al primer tema
                
                questions_to_insert.append((
                    quiz_id, t_id, q.get("pregunta", ""),
                    q.get("opcion_a", ""), q.get("opcion_b", ""),
                    q.get("opcion_c", ""), q.get("opcion_d", ""),
                    q.get("respuesta_correcta", ""), q.get("explicacion", ""),
                    q.get("chapter", ""), q.get("sub_chapter", "")
                ))

            cursor.executemany('''
                INSERT INTO quiz_preguntas 
                (quiz_id, tema_id, pregunta, opcion_a, opcion_b, opcion_c, opcion_d, respuesta_correcta, explicacion, chapter, sub_chapter)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', questions_to_insert)

            conn.commit()
            return ApiResponse(
                success=True,
                message="Quiz adaptativo generado correctamente",
                data=QuizGenerateOut(documento_id=data.documento_id, quiz_id=quiz_id, count=len(all_questions))
            )

        except Exception as e:
            if conn: conn.rollback()
            return ApiResponse(success=False, message="Error al generar quiz", error=str(e))
        finally:
            if conn: conn.close()
