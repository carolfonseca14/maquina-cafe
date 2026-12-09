"""Fixtures compartilhadas para os testes."""
from datetime import datetime, timedelta
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app import models  # noqa: F401
from app import relogio
from app.database import Base, get_db
from app.main import app
from app.seed import popular_dados_iniciais

@pytest.fixture
def db_session(tmp_path):
    """Cria banco SQLite temporário para cada teste."""
    engine = create_engine(
        f"sqlite:///{tmp_path / 'teste.db'}",
        connect_args={"check_same_thread": False}
    )
    Base.metadata.create_all(bind=engine)
    sessao = sessionmaker(
        bind=engine, autoflush=False, expire_on_commit=False
    )()
    popular_dados_iniciais(sessao)
    yield sessao
    sessao.close()
    engine.dispose()

@pytest.fixture
def client(db_session):
    """Cliente HTTP usando banco de teste."""
    def _get_db_teste():
        yield db_session
    app.dependency_overrides[get_db] = _get_db_teste
    yield TestClient(app)
    app.dependency_overrides.clear()

class RelogioFalso:
    """Relógio controlado pelo teste."""
    def __init__(self):
        self.atual = datetime(2026, 3, 10, 14, 30, 0)

    def agora(self) -> datetime:
        return self.atual

    def avancar(self, segundos: int) -> None:
        self.atual += timedelta(seconds=segundos)

@pytest.fixture(autouse=True)
def relogio_falso(monkeypatch):
    """Substitui o relógio real pelo relógio falso."""
    falso = RelogioFalso()
    monkeypatch.setattr(relogio, "agora", falso.agora)
    return falso
