"""Testa login e persistência dos tokens."""
import pytest
from app import config
from app.erros import NaoAutorizado
from app.repositories.token_repo import TokenRepository
from app.services.auth_service import login, validar_token

def test_login_salva_token(db_session):
    token = login(db_session, config.OPERADOR_USUARIO, config.OPERADOR_SENHA)
    assert len(token) == 64
    db_session.expire_all()
    assert TokenRepository(db_session).existe(token)
    validar_token(db_session, token)

@pytest.mark.parametrize("usuario,senha", [("incorreto", "admin123"), ("admin", "errada")])
def test_login_invalido(db_session, usuario, senha):
    with pytest.raises(NaoAutorizado):
        login(db_session, usuario, senha)

def test_token_invalido(db_session):
    with pytest.raises(NaoAutorizado):
        validar_token(db_session, "invalido")