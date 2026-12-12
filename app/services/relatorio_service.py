"""Relatório de vendas por período."""
from datetime import datetime, time
from app.dominio import centavos_para_reais
from app.erros import DadosInvalidos
from app.repositories.pedido_repo import PedidoRepository
from app.services.maquina_service import sincronizar_preparo

def gerar_relatorio(db, inicio, fim):
    """Agrupa vendas não canceladas pela bebida e pelo preço histórico."""
    sincronizar_preparo(db)
    if inicio > fim:
        raise DadosInvalidos("A data inicial deve ser anterior ou igual à final.")
    pedidos = PedidoRepository(db).listar_vendidos_no_periodo(
        datetime.combine(inicio, time.min), datetime.combine(fim, time.max))
    grupos = {}
    for pedido in pedidos:
        grupo = grupos.setdefault(pedido.produto_nome, {"quantidade": 0, "centavos": 0})
        grupo["quantidade"] += 1
        grupo["centavos"] += pedido.preco_centavos
    return {"inicio": inicio.isoformat(), "fim": fim.isoformat(),
            "quantidadeTotal": len(pedidos),
            "faturamentoTotal": centavos_para_reais(sum(p.preco_centavos for p in pedidos)),
            "porBebida": [{"produto": nome, "quantidade": g["quantidade"],
                           "faturamento": centavos_para_reais(g["centavos"])}
                          for nome, g in sorted(grupos.items())]}