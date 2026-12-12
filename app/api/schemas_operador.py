"""Formatos de entrada das rotas do operador."""
from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, Field, field_validator

class LoginEntrada(BaseModel):
    """Credenciais do operador."""
    usuario: str
    senha: str

class ReabastecimentoEntrada(BaseModel):
    """Item e quantidade inteira a acrescentar."""
    item: str
    quantidade: int = Field(gt=0, strict=True)

class PrecoEntrada(BaseModel):
    """Preço em reais com precisão máxima de centavos."""
    preco: Decimal = Field(gt=0, allow_inf_nan=False)

    @field_validator("preco")
    @classmethod
    def validar_centavos(cls, valor):
        """Rejeita frações de centavo."""
        if valor * 100 != (valor * 100).to_integral_value():
            raise ValueError("O preço deve ter no máximo duas casas decimais.")
        return valor

class ManutencaoEntrada(BaseModel):
    """Ação solicitada pelo operador."""
    acao: Literal["entrar", "sair"]