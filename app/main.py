"""Ponto de entrada da API."""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from app import models  # noqa: F401
from app.api import routes_cliente, routes_operador
from app.database import Base, SessionLocal, engine
from app.erros import registrar_handlers
from app.seed import popular_dados_iniciais

@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Cria tabelas e dados iniciais ao iniciar a API."""
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        popular_dados_iniciais(db)
    yield

app = FastAPI(
    title="API Máquina de Café",
    description="Back-end de uma máquina de café automática (projeto ESI).",
    version="1.0.0",
    lifespan=lifespan,
)

registrar_handlers(app)
app.include_router(routes_cliente.router)
app.include_router(routes_operador.router)
