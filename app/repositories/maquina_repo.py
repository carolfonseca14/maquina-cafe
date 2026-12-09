"""Acesso a dados do estado da máquina."""
from app.models import Maquina

class MaquinaRepository:
    """Repository da máquina."""
    def __init__(self, db):
        self.db = db

    def obter(self) -> Maquina:
        """Retorna o registro da máquina."""
        return self.db.get(Maquina, 1)
