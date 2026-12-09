"""Schemas de resposta das rotas do cliente."""
from pydantic import BaseModel, ConfigDict, Field


class ProdutoResposta(BaseModel):
    """Dados de um produto exibido no cardapio."""
    model_config = ConfigDict(populate_by_name=True)

    id: int
    nome: str
    preco: float
    tempo_preparo: int = Field(alias="tempoPreparo")
    disponivel: bool


class StatusResposta(BaseModel):
    """Situacao atual da maquina."""
    model_config = ConfigDict(populate_by_name=True)

    estado: str
    credito: float
    preparos_desde_limpeza: int = Field(alias="preparosDesdeLimpeza")
