"""Servicos de consulta do cliente, credito e troco."""
from app import config
from app.dominio import (
    EstadoMaquina,
    centavos_para_reais,
    consumo_do_pedido,
)
from app.erros import (
    Conflito,
    DadosInvalidos,
    MaquinaIndisponivel,
)
from app.repositories.maquina_repo import MaquinaRepository
from app.repositories.produto_repo import ProdutoRepository
from app.repositories.reservatorio_repo import ReservatorioRepository
from app.services.maquina_service import sincronizar_preparo


def listar_cardapio(db) -> list[dict]:
    """Lista produtos e informa se ha estoque para prepara-los."""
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


def inserir_credito(db, valor: float) -> dict:
    """Insere credito validando estado, valores aceitos e limite."""
    maquina = sincronizar_preparo(db)

    if maquina.estado == EstadoMaquina.PREPARANDO.value:
        raise Conflito(
            "A maquina esta preparando uma bebida.",
            codigo="MAQUINA_OCUPADA",
        )

    if maquina.estado in (
        EstadoMaquina.MANUTENCAO.value,
        EstadoMaquina.AGUARDANDO_LIMPEZA.value,
    ):
        raise MaquinaIndisponivel(
            "A maquina esta indisponivel no momento."
        )

    valor_centavos = int(round(valor * 100))

    if valor_centavos not in config.VALORES_ACEITOS_CENTAVOS:
        raise DadosInvalidos(
            "O valor informado nao e aceito pela maquina.",
            codigo="VALOR_NAO_ACEITO",
        )

    if (
        maquina.credito_centavos + valor_centavos
        > config.CREDITO_MAXIMO_CENTAVOS
    ):
        raise DadosInvalidos(
            "O limite maximo de credito e R$ 50,00.",
            codigo="CREDITO_LIMITE_EXCEDIDO",
        )

    maquina.credito_centavos += valor_centavos
    db.commit()

    return {
        "credito": centavos_para_reais(maquina.credito_centavos)
    }


def devolver_troco(db) -> dict:
    """Devolve todo o credito acumulado e zera o saldo."""
    maquina = MaquinaRepository(db).obter()

    valor_devolvido = maquina.credito_centavos
    maquina.credito_centavos = 0
    db.commit()

    return {
        "valorDevolvido": centavos_para_reais(valor_devolvido),
        "credito": 0.0,
    }
