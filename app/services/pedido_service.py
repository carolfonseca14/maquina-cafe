"""Regras de negocio para criacao, consulta e cancelamento de pedidos."""

from datetime import timedelta

from app import relogio
from app.dominio import (
    EstadoMaquina,
    StatusPedido,
    centavos_para_reais,
    consumo_do_pedido,
)
from app.erros import (
    Conflito,
    CreditoInsuficiente,
    MaquinaIndisponivel,
    NaoEncontrado,
)
from app.models import Pedido
from app.repositories.maquina_repo import MaquinaRepository
from app.repositories.pedido_repo import PedidoRepository
from app.repositories.produto_repo import ProdutoRepository
from app.repositories.reservatorio_repo import ReservatorioRepository
from app.services.maquina_service import sincronizar_preparo


def _pedido_para_resposta(pedido):
    """Converte um pedido ORM em dicionario para a API."""
    return {
        "id": pedido.id,
        "produtoId": pedido.produto_id,
        "produto": pedido.produto_nome,
        "acucar": pedido.acucar,
        "preco": centavos_para_reais(pedido.preco_centavos),
        "status": pedido.status,
        "criadoEm": pedido.criado_em.isoformat(),
        "previsaoTermino": pedido.previsao_termino.isoformat(),
    }


def criar_pedido(db, produto_id: int, acucar: int) -> dict:
    """Valida e registra um pedido, cobrando e consumindo o estoque."""

    # 1. Sincroniza eventual preparo que ja terminou.
    maquina = sincronizar_preparo(db)

    # 2. Verifica se o produto existe.
    produto = ProdutoRepository(db).buscar(produto_id)
    if produto is None:
        raise NaoEncontrado(
            "Produto nao encontrado.",
            codigo="PRODUTO_NAO_ENCONTRADO",
        )

    # 3. Verifica o estado da maquina.
    if maquina.estado in (
        EstadoMaquina.MANUTENCAO.value,
        EstadoMaquina.AGUARDANDO_LIMPEZA.value,
    ):
        raise MaquinaIndisponivel(
            "A maquina esta indisponivel no momento."
        )

    if maquina.estado == EstadoMaquina.PREPARANDO.value:
        raise Conflito(
            "A maquina esta preparando outra bebida.",
            codigo="MAQUINA_OCUPADA",
        )

    # 4. Verifica se ha credito suficiente.
    if maquina.credito_centavos < produto.preco_centavos:
        raise CreditoInsuficiente(
            "O credito disponivel nao cobre o preco da bebida."
        )

    # 5. Calcula o consumo e verifica todos os reservatorios.
    consumo = consumo_do_pedido(produto, acucar)
    repositorio_estoque = ReservatorioRepository(db)

    for item, quantidade in consumo.items():
        reservatorio = repositorio_estoque.buscar(item)

        if reservatorio is None or reservatorio.atual < quantidade:
            raise Conflito(
                f"Estoque insuficiente para o item: {item}.",
                codigo="ESTOQUE_INSUFICIENTE",
            )

    # 6. Debita o credito e desconta o estoque.
    maquina.credito_centavos -= produto.preco_centavos

    for item, quantidade in consumo.items():
        reservatorio = repositorio_estoque.buscar(item)
        reservatorio.atual -= quantidade

    # 7. Cria o pedido e inicia o preparo.
    agora = relogio.agora()
    pedido = Pedido(
        produto_id=produto.id,
        produto_nome=produto.nome,
        acucar=acucar,
        preco_centavos=produto.preco_centavos,
        status=StatusPedido.EM_PREPARO.value,
        criado_em=agora,
        previsao_termino=agora + timedelta(
            seconds=produto.tempo_preparo_s
        ),
    )

    PedidoRepository(db).adicionar(pedido)
    maquina.estado = EstadoMaquina.PREPARANDO.value
    db.commit()
    db.refresh(pedido)

    return _pedido_para_resposta(pedido)


def consultar_pedido(db, pedido_id: int) -> dict:
    """Consulta um pedido e sincroniza seu preparo antes de responder."""

    sincronizar_preparo(db)

    pedido = PedidoRepository(db).buscar(pedido_id)

    if pedido is None:
        raise NaoEncontrado(
            "Pedido nao encontrado.",
            codigo="PEDIDO_NAO_ENCONTRADO",
        )

    return _pedido_para_resposta(pedido)


def cancelar_pedido(db, pedido_id: int) -> dict:
    """Cancela pedido em preparo, devolvendo o valor sem repor estoque."""

    maquina = sincronizar_preparo(db)
    pedido = PedidoRepository(db).buscar(pedido_id)

    if pedido is None:
        raise NaoEncontrado(
            "Pedido nao encontrado.",
            codigo="PEDIDO_NAO_ENCONTRADO",
        )

    if pedido.status != StatusPedido.EM_PREPARO.value:
        raise Conflito(
            "Este pedido nao pode mais ser cancelado.",
            codigo="PEDIDO_NAO_CANCELAVEL",
        )

    # Devolve o preco ao credito. O estoque nao e devolvido.
    maquina.credito_centavos += pedido.preco_centavos
    pedido.status = StatusPedido.CANCELADO.value
    maquina.estado = EstadoMaquina.PRONTA.value

    db.commit()
    db.refresh(pedido)

    return {
        **_pedido_para_resposta(pedido),
        "credito": centavos_para_reais(maquina.credito_centavos),
    }
