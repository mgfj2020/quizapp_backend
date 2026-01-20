from pydantic import BaseModel

class DocumentShowOut(BaseModel):
    id: int
    filename: str
    upload_date: str
    checksum: str
    size: int
    estado: str
