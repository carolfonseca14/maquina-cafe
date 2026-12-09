"""Exceções de negócio e tratamento padronizado de erros."""
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

class ErroNegocio(Exception):
    """Erro base de negócio."""
    status_code = 400
    codigo_padrao = "ERRO"

    def __init__(self, mensagem: str, codigo: str | None = None):
        super().__init__(mensagem)
        self.mensagem = mensagem
        self.codigo = codigo or self.codigo_padrao

class DadosInvalidos(ErroNegocio):
    status_code = 400
    codigo_padrao = "DADOS_INVALIDOS"

class NaoAutorizado(ErroNegocio):
    status_code = 401
    codigo_padrao = "NAO_AUTORIZADO"

class CreditoInsuficiente(ErroNegocio):
    status_code = 402
    codigo_padrao = "CREDITO_INSUFICIENTE"

class NaoEncontrado(ErroNegocio):
    status_code = 404
    codigo_padrao = "NAO_ENCONTRADO"

class Conflito(ErroNegocio):
    status_code = 409
    codigo_padrao = "CONFLITO"

class AcimaDaCapacidade(ErroNegocio):
    status_code = 422
    codigo_padrao = "ACIMA_DA_CAPACIDADE"

class MaquinaIndisponivel(ErroNegocio):
    status_code = 503
    codigo_padrao = "MAQUINA_INDISPONIVEL"

def registrar_handlers(app: FastAPI) -> None:
    """Registra os handlers de exceções."""

    @app.exception_handler(ErroNegocio)
    async def _erro_negocio(_request: Request, exc: ErroNegocio):
        return JSONResponse(
            status_code=exc.status_code,
            content={"erro": exc.codigo, "mensagem": exc.mensagem}
        )

    @app.exception_handler(RequestValidationError)
    async def _erro_validacao(_request: Request, exc: RequestValidationError):
        detalhes = "; ".join(
            f"{'.'.join(str(p) for p in e['loc'][1:])}: {e['msg']}"
            for e in exc.errors()
        )
        return JSONResponse(
            status_code=400,
            content={"erro": "DADOS_INVALIDOS", "mensagem": detalhes}
        )
