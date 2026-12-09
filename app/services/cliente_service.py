"""Servicos de consulta do cliente: cardapio e status."""
from app.dominio import centavos_para_reais, consumo_do_pedido
from app.repositories.maquina_repo import MaquinaRepository
from app.repositories.produto_repo import ProdutoRepository
from app.repositories.reservatorio_repo import ReservatorioRepository
from app.services.maquina_service import sincronizar_preparo


def listar_cardapio(db) -> list[dict]:
    """Lista os produtos e informa se ha estoque para prepara-los."""
    sincronizar_preparo(db)

    produtos = ProdutoRepository(db).listar()
    niveis = ReservatorioRepository(db).niveis()

    cardapio = []

    for produto in produtos:
        consumo = consumo_do_pedido(produto, 0)

        disponivel = all(
            niveis.get(item, 0) >= quantidade
            for item, quantidade in consumo.items()
        )

        cardapio.append({
            "id": produto.id,
            "nome": produto.nome,
            "preco": centavos_para_reais(produto.preco_centavos),
            "tempoPreparo": produto.tempo_preparo_s,
            "disponivel": disponivel,
        })

    return cardapio


def obter_status(db) -> dict:
    """Retorna o estado atual e as informacoes da maquina."""
    maquina = sincronizar_preparo(db)

    return {
        "estado": maquina.estado,
        "credito": centavos_para_reais(maquina.credito_centavos),
        "preparosDesdeLimpeza": maquina.preparos_desde_limpeza,
    }
