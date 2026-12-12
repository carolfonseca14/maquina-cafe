"""Autenticação e validação do operador."""
import secrets
from app import config, relogio
from app.erros import NaoAutorizado
from app.repositories.token_repo import TokenRepository
from app.services.maquina_service import sincronizar_preparo

def login(db, usuario, senha):
    """Confere as credenciais e gera um token persistente."""
    sincronizar_preparo(db)
    usuario_valido = secrets.compare_digest(usuario.encode(), config.OPERADOR_USUARIO.encode())
    senha_valida = secrets.compare_digest(senha.encode(), config.OPERADOR_SENHA.encode())
    if not (usuario_valido and senha_valida):
        raise NaoAutorizado("Usuário ou senha inválidos.", codigo="CREDENCIAIS_INVALIDAS")
    token = secrets.token_hex(32)
    TokenRepository(db).salvar(token, relogio.agora())
    db.commit()
    return token

def validar_token(db, token):
    """Rejeita um token ausente ou desconhecido."""
    if not token or not TokenRepository(db).existe(token):
        raise NaoAutorizado("Token ausente ou inválido.")