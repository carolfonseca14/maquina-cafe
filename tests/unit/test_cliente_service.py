"""Testes unitarios dos servicos de cardapio e status."""
from app.dominio import EstadoMaquina
from app.models import Reservatorio
from app.services.cliente_service import listar_cardapio, obter_status


def test_cardapio_tem_cinco_produtos_e_todos_disponiveis(db_session):
    cardapio = listar_cardapio(db_session)

    assert len(cardapio) == 5
    assert all(produto["disponivel"] for produto in cardapio)

    assert cardapio[0] == {
        "id": 1,
        "nome": "Café expresso",
        "preco": 4.0,
        "tempoPreparo": 5,
        "disponivel": True,
    }


def test_cardapio_indica_bebidas_indisponiveis_quando_falta_leite(db_session):
    leite = db_session.get(Reservatorio, "leite")
    leite.atual = 0
    db_session.commit()

    cardapio = listar_cardapio(db_session)

    disponibilidade = {
        produto["nome"]: produto["disponivel"]
        for produto in cardapio
    }

    assert disponibilidade["Café expresso"] is True
    assert disponibilidade["Café longo"] is True
    assert disponibilidade["Café com leite"] is False
    assert disponibilidade["Cappuccino"] is False
    assert disponibilidade["Chocolate quente"] is False


def test_status_inicial_da_maquina(db_session):
    status = obter_status(db_session)

    assert status == {
        "estado": EstadoMaquina.PRONTA.value,
        "credito": 0.0,
        "preparosDesdeLimpeza": 0,
    }


def test_status_reflete_credito_e_estado_atual(db_session):
    from app.repositories.maquina_repo import MaquinaRepository

    maquina = MaquinaRepository(db_session).obter()
    maquina.credito_centavos = 1500
    maquina.estado = EstadoMaquina.MANUTENCAO.value
    maquina.preparos_desde_limpeza = 7
    db_session.commit()

    status = obter_status(db_session)

    assert status == {
        "estado": "MANUTENCAO",
        "credito": 15.0,
        "preparosDesdeLimpeza": 7,
    }
