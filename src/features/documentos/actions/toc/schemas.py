from pydantic import BaseModel
from typing import List, Optional

class TocItem(BaseModel):
    id: int
    titulo: str
    pagina_inicio: int
    pagina_fin: int
    nivel: int
    id_padre: Optional[int] = None

class DocumentTocOut(BaseModel):
    structure: List[TocItem]
