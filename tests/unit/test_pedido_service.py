"""Testes unitarios das regras de pedidos."""

import pytest

from app.dominio import EstadoMaquina, StatusPedido
from app.erros import (
    Conflito,
    CreditoInsuficiente,
    MaquinaIndisponivel,
    NaoEncontrado,
)
from app.models import Maquina, Reservatorio
from app.repositories.maquina_repo import MaquinaRepository
from app.repositories.reservatorio_repo import ReservatorioRepository
from app.services.cliente_service import inserir_credito
from app.services.pedido_service import (
    criar_pedido,
    consultar_pedido,
    cancelar_pedido,
)


def preparar_credito(db, valor=10):
    inserir_credito(db, valor)


def test_criar_cappuccino_com_dois_acucares(db_session):
    preparar_credito(db_session, 10)

    resposta = criar_pedido(db_session, 4, 2)

    assert resposta["status"] == "EM_PREPARO"
    assert resposta["produto"] == "Cappuccino"
    assert resposta["preco"] == 6.5

    maquina = MaquinaRepository(db_session).obter()
    assert maquina.credito_centavos == 350
    assert maquina.estado == EstadoMaquina.PREPARANDO.value

    niveis = ReservatorioRepository(db_session).niveis()
    assert niveis == {
        "agua": 1960,
        "cafe": 492,
        "leite": 900,
        "chocolate": 395,
        "acucar": 290,
        "copos": 49,
    }


def test_segundo_pedido_com_maquina_preparando_da_conflito(db_session):
    preparar_credito(db_session, 20)
    criar_pedido(db_session, 4, 0)

    with pytest.raises(Conflito) as erro:
        criar_pedido(db_session, 1, 0)

    assert erro.value.codigo == "MAQUINA_OCUPADA"


def test_consulta_conclui_pedido_apos_tempo_de_preparo(
    db_session, relogio_falso
):
    preparar_credito(db_session, 10)
    criado = criar_pedido(db_session, 4, 0)

    relogio_falso.avancar(11)
    resposta = consultar_pedido(db_session, criado["id"])
    assert resposta["status"] == StatusPedido.EM_PREPARO.value

    relogio_falso.avancar(1)
    resposta = consultar_pedido(db_session, criado["id"])
    assert resposta["status"] == StatusPedido.CONCLUIDO.value

    maquina = MaquinaRepository(db_session).obter()
    assert maquina.estado == EstadoMaquina.PRONTA.value


def test_credito_insuficiente_nao_altera_estoque(db_session):
    preparar_credito(db_session, 5)
    niveis_antes = ReservatorioRepository(db_session).niveis()

    with pytest.raises(CreditoInsuficiente):
        criar_pedido(db_session, 4, 0)

    assert ReservatorioRepository(db_session).niveis() == niveis_antes


def test_produto_inexistente(db_session):
    preparar_credito(db_session, 10)

    with pytest.raises(NaoEncontrado) as erro:
        criar_pedido(db_session, 99, 0)

    assert erro.value.codigo == "PRODUTO_NAO_ENCONTRADO"


def test_estoque_insuficiente_nao_cria_pedido(db_session):
    preparar_credito(db_session, 10)
    ReservatorioRepository(db_session).buscar("copos").atual = 0
    db_session.commit()

    with pytest.raises(Conflito) as erro:
        criar_pedido(db_session, 4, 0)

    assert erro.value.codigo == "ESTOQUE_INSUFICIENTE"


@pytest.mark.parametrize(
    "estado",
    [
        EstadoMaquina.MANUTENCAO.value,
        EstadoMaquina.AGUARDANDO_LIMPEZA.value,
    ],
)
def test_maquina_indisponivel_nao_aceita_pedido(db_session, estado):
    preparar_credito(db_session, 10)
    maquina = MaquinaRepository(db_session).obter()
    maquina.estado = estado
    db_session.commit()

    with pytest.raises(MaquinaIndisponivel):
        criar_pedido(db_session, 4, 0)


def test_cancelamento_devolve_credito_mas_nao_estoque(db_session):
    preparar_credito(db_session, 10)
    criado = criar_pedido(db_session, 4, 2)

    estoque_apos_pedido = ReservatorioRepository(db_session).niveis()
    resposta = cancelar_pedido(db_session, criado["id"])

    assert resposta["status"] == StatusPedido.CANCELADO.value
    assert resposta["credito"] == 10.0

    maquina = MaquinaRepository(db_session).obter()
    assert maquina.estado == EstadoMaquina.PRONTA.value
    assert maquina.credito_centavos == 1000

    assert ReservatorioRepository(db_session).niveis() == estoque_apos_pedido


def test_cancelar_pedido_concluido_da_conflito(
    db_session, relogio_falso
):
    preparar_credito(db_session, 10)
    criado = criar_pedido(db_session, 4, 0)

    relogio_falso.avancar(12)
    consultar_pedido(db_session, criado["id"])

    with pytest.raises(Conflito) as erro:
        cancelar_pedido(db_session, criado["id"])

    assert erro.value.codigo == "PEDIDO_NAO_CANCELAVEL"


def test_consultar_pedido_inexistente(db_session):
    with pytest.raises(NaoEncontrado):
        consultar_pedido(db_session, 999)


def test_cancelar_pedido_inexistente(db_session):
    with pytest.raises(NaoEncontrado):
        cancelar_pedido(db_session, 999)
