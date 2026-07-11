from fastapi import FastAPI

from app.core.config import settings
from app.routers import auth

app = FastAPI(title=settings.app_name)

app.include_router(auth.router)


@app.get("/health")
async def health_check():
    """Endpoint simples pra confirmar que a API está de pé (útil para monitoramento)."""
    return {"status": "ok"}