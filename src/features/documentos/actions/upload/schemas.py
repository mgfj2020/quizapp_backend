from pydantic import BaseModel

class DocumentUploadOut(BaseModel):
    filename: str
    size: int
    success: bool
