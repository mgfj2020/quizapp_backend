from pydantic import BaseModel
from typing import List

class DocumentListOut(BaseModel):
    id: int
    filename: str
    upload_date: str
    checksum: str
    size: int
    estado: str

class DocumentListResponse(BaseModel):
    items: List[DocumentListOut]
