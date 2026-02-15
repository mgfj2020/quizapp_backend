import sqlite3
from src.core.responses import ApiResponse
from src.core.config import SQLITE_PATH
from .schemas import DocumentShowOut

class DocumentShowService:
    @staticmethod
    def process(doc_id: int) -> ApiResponse[DocumentShowOut]:
        try:
            conn = sqlite3.connect(SQLITE_PATH)
            cursor = conn.cursor()
            cursor.execute('SELECT id, filename, upload_date, checksum, size, estado FROM documentos WHERE id = ?', (doc_id,))
            row = cursor.fetchone()
            conn.close()

            if not row:
                return ApiResponse(
                    success=False,
                    message="Documento no encontrado",
                    error="ID no válido"
                )

            item = DocumentShowOut(
                id=row[0],
                filename=row[1],
                upload_date=row[2],
                checksum=row[3],
                size=row[4],
                estado=row[5]
            )

            return ApiResponse(
                success=True,
                message="Detalle del documento obtenido correctamente",
                data=item
            )
        except Exception as e:
            return ApiResponse(
                success=False,
                message="Error al obtener el detalle del documento",
                error=str(e)
            )
