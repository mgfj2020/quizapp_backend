from fastapi import FastAPI, Request, Depends
import uvicorn
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, RedirectResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from src.features.auth.router import router as auth_router
from src.features.home.router import router as main_router
from src.core.responses import ApiResponse

from src.core.config import init_resources

app = FastAPI()

# Inicializar recursos (SQLite, Chroma, Directorios) al arrancar
init_resources()


# 🔥 Redirect global REAL
@app.get("/")
def root():
    return RedirectResponse(url="/main")

# -----------------------------
# CORS para permitir Angular
# -----------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------
# Routers
# -----------------------------
app.include_router(auth_router, prefix="/auth", tags=["Auth"])
app.include_router(main_router, prefix="/main", tags=["Main"])

from src.features.demo.router import router as demo_router
app.include_router(demo_router, prefix="/demo", tags=["Demo"])

from src.features.documentos.router import router as documentos_router
app.include_router(documentos_router, prefix="/documentos", tags=["Documentos"])

"""
# para generar seguridad

from src.features.auth.dependencies import auth_required

app.include_router(
    demo_router, 
    prefix="/demo", 
    tags=["Demo"], 
    dependencies=[Depends(auth_required)] # <--- Aquí
)
"""


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    if exc.status_code == 404 and request.method == "GET":
        return RedirectResponse(url="/main")
    
    return JSONResponse(
        status_code=exc.status_code,
        content=ApiResponse.fail(
            message=str(exc.detail),
            error=f"HTTP {exc.status_code}"
        ).model_dump()
    )


if __name__ == "__main__":
    uvicorn.run("src.main:app", host="0.0.0.0", port=8000, reload=True)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content=ApiResponse.fail(
            message="Error interno del servidor",
            error=str(exc)
        ).model_dump()
    )