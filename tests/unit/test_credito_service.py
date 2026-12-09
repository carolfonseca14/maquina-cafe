"""Testes unitarios de credito e troco."""
import pytest

from app.dominio import EstadoMaquina
from app.erros import Conflito, DadosInvalidos, MaquinaIndisponivel
from app.repositories.maquina_repo import MaquinaRepository
from app.services.cliente_service import inserir_credito, devolver_troco


@pytest.mark.parametrize("valor", [0.5, 1, 2, 5, 10, 20])
def test_valores_aceitos(valor, db_session):
    resultado = inserir_credito(db_session, valor)
    assert resultado["credito"] == valor


@pytest.mark.parametrize("valor", [0.3, 3, 0, -1, 100])
def test_valores_nao_aceitos(valor, db_session):
    with pytest.raises(DadosInvalidos) as erro:
        inserir_credito(db_session, valor)

    assert erro.value.codigo == "VALOR_NAO_ACEITO"


def test_limite_maximo_de_credito(db_session):
    inserir_credito(db_session, 20)
    inserir_credito(db_session, 20)
    resultado = inserir_credito(db_session, 10)

    assert resultado["credito"] == 50

    with pytest.raises(DadosInvalidos) as erro:
        inserir_credito(db_session, 0.5)

    assert erro.value.codigo == "CREDITO_LIMITE_EXCEDIDO"
    assert obter_credito(db_session) == 5000


def obter_credito(db):
    return MaquinaRepository(db).obter().credito_centavos


def test_devolver_troco_com_credito(db_session):
    inserir_credito(db_session, 2)
    inserir_credito(db_session, 1)
    inserir_credito(db_session, 0.5)

    resultado = devolver_troco(db_session)

    assert resultado == {
        "valorDevolvido": 3.5,
        "credito": 0.0,
    }
    assert obter_credito(db_session) == 0


def test_devolver_troco_sem_credito(db_session):
    resultado = devolver_troco(db_session)

    assert resultado == {
        "valorDevolvido": 0.0,
        "credito": 0.0,
    }


def test_credito_bloqueado_durante_preparo(db_session):
    maquina = MaquinaRepository(db_session).obter()
    maquina.estado = EstadoMaquina.PREPARANDO.value
    db_session.commit()

    with pytest.raises(Conflito) as erro:
        inserir_credito(db_session, 5)

    assert erro.value.codigo == "MAQUINA_OCUPADA"


@pytest.mark.parametrize(
    "estado",
    [
        EstadoMaquina.MANUTENCAO.value,
        EstadoMaquina.AGUARDANDO_LIMPEZA.value,
    ],
)
def test_credito_bloqueado_quando_maquina_indisponivel(
    estado, db_session
):
    maquina = MaquinaRepository(db_session).obter()
    maquina.estado = estado
    db_session.commit()

    with pytest.raises(MaquinaIndisponivel):
        inserir_credito(db_session, 5)
