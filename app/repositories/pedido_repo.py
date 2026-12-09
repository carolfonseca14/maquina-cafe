"""Acesso a dados de pedidos."""
from datetime import datetime
from sqlalchemy import select
from app.dominio import StatusPedido
from app.models import Pedido

class PedidoRepository:
    """Repository de Pedido."""
    def __init__(self, db):
        self.db = db

    def adicionar(self, pedido: Pedido) -> Pedido:
        """Adiciona pedido e gera id, sem commit."""
        self.db.add(pedido)
        self.db.flush()
        return pedido

    def buscar(self, pedido_id: int) -> Pedido | None:
        """Busca pedido pelo id."""
        return self.db.get(Pedido, pedido_id)

    def buscar_em_preparo(self) -> Pedido | None:
        """Busca pedido em preparo."""
        consulta = select(Pedido).where(
            Pedido.status == StatusPedido.EM_PREPARO.value
        )
        return self.db.scalars(consulta).first()

    def listar_vendidos_no_periodo(
        self, inicio: datetime, fim: datetime
    ) -> list[Pedido]:
        """Lista pedidos não cancelados dentro do período."""
        consulta = select(Pedido).where(
            Pedido.status != StatusPedido.CANCELADO.value,
            Pedido.criado_em >= inicio,
            Pedido.criado_em <= fim,
        )
        return list(self.db.scalars(consulta))
