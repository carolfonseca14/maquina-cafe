"""Testes das regras do operador."""
import pytest
from app.erros import AcimaDaCapacidade, Conflito, DadosInvalidos, NaoEncontrado
from app.repositories.maquina_repo import MaquinaRepository
from app.repositories.reservatorio_repo import ReservatorioRepository
from app.repositories.produto_repo import ProdutoRepository
from app.services.operador_service import consultar_estoque, reabastecer, alterar_preco, alterar_manutencao, registrar_limpeza

def test_limite_alerta(db_session):
    agua = ReservatorioRepository(db_session).buscar("agua")
    for valor, esperado in [(399, True), (400, False)]:
        agua.atual = valor
        db_session.commit()
        dados = consultar_estoque(db_session)["reservatorios"]
        assert next(r for r in dados if r["item"] == "agua")["nivelBaixo"] is esperado

def test_reabastecimento_limites(db_session):
    agua = ReservatorioRepository(db_session).buscar("agua")
    agua.atual = 1900
    db_session.commit()
    with pytest.raises(Conflito):
        reabastecer(db_session, "agua", 100)
    MaquinaRepository(db_session).obter().estado = "MANUTENCAO"
    db_session.commit()
    with pytest.raises(AcimaDaCapacidade):
        reabastecer(db_session, "agua", 101)
    assert reabastecer(db_session, "agua", 100)["atual"] == 2000
    with pytest.raises(NaoEncontrado):
        reabastecer(db_session, "suco", 1)
    for quantidade in (0, -5):
        with pytest.raises(DadosInvalidos):
            reabastecer(db_session, "agua", quantidade)

def test_preco(db_session):
    assert alterar_preco(db_session, 1, 5.50)["preco"] == 5.5
    assert ProdutoRepository(db_session).buscar(1).preco_centavos == 550
    for preco in (0, -1, 0.001):
        with pytest.raises(DadosInvalidos):
            alterar_preco(db_session, 1, preco)
    with pytest.raises(NaoEncontrado):
        alterar_preco(db_session, 99, 5)

def test_manutencao_limpeza_pendente(db_session):
    maquina = MaquinaRepository(db_session).obter()
    maquina.estado = "AGUARDANDO_LIMPEZA"
    maquina.preparos_desde_limpeza = 30
    db_session.commit()
    assert alterar_manutencao(db_session, "entrar")["estado"] == "MANUTENCAO"
    assert alterar_manutencao(db_session, "sair")["estado"] == "AGUARDANDO_LIMPEZA"
    alterar_manutencao(db_session, "entrar")
    assert registrar_limpeza(db_session)["preparosDesdeLimpeza"] == 0
    assert alterar_manutencao(db_session, "sair")["estado"] == "PRONTA"
    with pytest.raises(Conflito):
        registrar_limpeza(db_session)

def test_entrada_em_estado_invalido(db_session):
    maquina = MaquinaRepository(db_session).obter()
    maquina.estado = "PREPARANDO"
    db_session.commit()
    with pytest.raises(Conflito):
        alterar_manutencao(db_session, "entrar")