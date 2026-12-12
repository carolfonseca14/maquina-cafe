"""Schemas de entrada e resposta das rotas do cliente."""

from pydantic import BaseModel, Field


class ProdutoResposta(BaseModel):
    id: int
    nome: str
    preco: float
    tempoPreparo: int
    disponivel: bool


class StatusResposta(BaseModel):
    estado: str
    credito: float
    preparosDesdeLimpeza: int


class CreditoEntrada(BaseModel):
    valor: float


class CreditoResposta(BaseModel):
    credito: float


class TrocoResposta(BaseModel):
    valorDevolvido: float
    credito: float


class PedidoEntrada(BaseModel):
    produto_id: int
    acucar: int = Field(ge=0, le=3)


class PedidoResposta(BaseModel):
    id: int
    produtoId: int
    produto: str
    acucar: int
    preco: float
    status: str
    criadoEm: str
    previsaoTermino: str


class PedidoCanceladoResposta(PedidoResposta):
    credito: float
