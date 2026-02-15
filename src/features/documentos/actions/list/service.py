import sqlite3
from src.core.responses import ApiResponse
from src.core.config import SQLITE_PATH
from .schemas import DocumentListOut
from typing import List

class DocumentListService:
    @staticmethod
    def process() -> ApiResponse[List[DocumentListOut]]:
        try:
            conn = sqlite3.connect(SQLITE_PATH)
            cursor = conn.cursor()
            cursor.execute('SELECT id, filename, upload_date, checksum, size, estado FROM documentos ORDER BY upload_date DESC')
            rows = cursor.fetchall()
            conn.close()

            items = [
                DocumentListOut(
                    id=row[0],
                    filename=row[1],
                    upload_date=row[2],
                    checksum=row[3],
                    size=row[4],
                    estado=row[5]
                ) for row in rows
            ]

            return ApiResponse(
                success=True,
                message="Listado de documentos obtenido correctamente",
                data=items
            )
        except Exception as e:
            return ApiResponse(
                success=False,
                message="Error al obtener el listado de documentos",
                error=str(e)
            )
