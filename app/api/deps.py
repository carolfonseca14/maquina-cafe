"""Dependência de autenticação HTTP do operador."""
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from app.database import get_db
from app.services.auth_service import validar_token

bearer = HTTPBearer(auto_error=False)

def exigir_operador(cred: HTTPAuthorizationCredentials | None = Depends(bearer), db=Depends(get_db)):
    """Valida o token Bearer enviado na requisição."""
    validar_token(db, cred.credentials if cred else None)