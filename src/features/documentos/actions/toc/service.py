import sqlite3
from src.core.responses import ApiResponse
from src.core.config import SQLITE_PATH
from .schemas import DocumentTocOut, TocItem

class DocumentTocService:
    @staticmethod
    def process(doc_id: int) -> ApiResponse[DocumentTocOut]:
        try:
            conn = sqlite3.connect(SQLITE_PATH)
            cursor = conn.cursor()
            
            # Obtener todos los items del TOC para el documento
            cursor.execute('''
                SELECT id, titulo, pagina_inicio, pagina_fin, nivel, id_padre 
                FROM tabla_contenidos 
                WHERE documento_id = ? 
                ORDER BY pagina_inicio ASC
            ''', (doc_id,))
            
            rows = cursor.fetchall()
            conn.close()

            structure = []
            for row in rows:
                item = TocItem(
                    id=row[0],
                    titulo=row[1],
                    pagina_inicio=row[2],
                    pagina_fin=row[3],
                    nivel=row[4],
                    id_padre=row[5]
                )
                structure.append(item)

            return ApiResponse(
                success=True,
                message="Tabla de contenidos obtenida correctamente",
                data=DocumentTocOut(structure=structure)
            )
        except Exception as e:
            return ApiResponse(
                success=False,
                message="Error al obtener la tabla de contenidos",
                error=str(e)
            )
