"""Acesso a dados dos reservatórios."""
from sqlalchemy import select
from app.models import Reservatorio

class ReservatorioRepository:
    """Repository de Reservatorio."""
    def __init__(self, db):
        self.db = db

    def listar(self) -> list[Reservatorio]:
        """Lista reservatórios."""
        return list(self.db.scalars(select(Reservatorio)))

    def buscar(self, item: str) -> Reservatorio | None:
        """Busca reservatório pelo nome."""
        return self.db.get(Reservatorio, item)

    def niveis(self) -> dict:
        """Retorna quantidades atuais."""
        return {r.item: r.atual for r in self.listar()}
