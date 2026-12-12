"""Regras compartilhadas sobre o estado da máquina."""
from app import config, relogio
from app.dominio import EstadoMaquina, StatusPedido
from app.models import Maquina
from app.repositories.maquina_repo import MaquinaRepository
from app.repositories.pedido_repo import PedidoRepository

def sincronizar_preparo(db) -> Maquina:
    """Conclui o preparo quando o tempo previsto termina."""
    maquina = MaquinaRepository(db).obter()
    pedido = PedidoRepository(db).buscar_em_preparo()

    if pedido is not None and relogio.agora() >= pedido.previsao_termino:
        pedido.status = StatusPedido.CONCLUIDO.value
        maquina.preparos_desde_limpeza += 1

        if maquina.preparos_desde_limpeza >= config.LIMITE_PREPAROS_LIMPEZA:
            maquina.estado = EstadoMaquina.AGUARDANDO_LIMPEZA.value
        else:
            maquina.estado = EstadoMaquina.PRONTA.value

        db.commit()

    return maquina
