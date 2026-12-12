"""Acesso aos tokens do operador."""

from app.models import TokenOperador


class TokenRepository:
    """Persiste e consulta tokens."""

    def __init__(self, db):
        self.db = db

    def salvar(self, token, criado_em):
        """Adiciona um token à sessão."""
        self.db.add(
            TokenOperador(
                token=token,
                criado_em=criado_em
            )
        )

    def existe(self, token):
        """Verifica se o token foi cadastrado."""
        return self.db.get(TokenOperador, token) is not None