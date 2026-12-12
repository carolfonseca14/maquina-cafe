"""Acesso a dados de produtos."""
from sqlalchemy import select
from app.models import Produto

class ProdutoRepository:
    """Repository de Produto."""
    def __init__(self, db):
        self.db = db

    def listar(self) -> list[Produto]:
        """Lista produtos ordenados por id."""
        return list(self.db.scalars(select(Produto).order_by(Produto.id)))

    def buscar(self, produto_id: int) -> Produto | None:
        """Busca produto pelo id."""
        return self.db.get(Produto, produto_id)
