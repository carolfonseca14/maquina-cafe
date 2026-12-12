"""Rotas HTTP disponibilizadas para o cliente."""
from fastapi import APIRouter, Depends

from app.api.schemas_cliente import (
    CreditoEntrada,
    CreditoResposta,
    ProdutoResposta,
    StatusResposta,
    TrocoResposta,
)
from app.database import get_db
from app.services.cliente_service import (
    devolver_troco,
    inserir_credito,
    listar_cardapio,
    obter_status,
)

router = APIRouter(tags=["Cliente"])


@router.get("/produtos", response_model=list[ProdutoResposta])
def consultar_produtos(db=Depends(get_db)):
    """Retorna o cardapio com a disponibilidade de cada bebida."""
    return listar_cardapio(db)


@router.get("/status", response_model=StatusResposta)
def consultar_status(db=Depends(get_db)):
    """Retorna o estado e as informacoes atuais da maquina."""
    return obter_status(db)


@router.post("/credito", response_model=CreditoResposta)
def adicionar_credito(entrada: CreditoEntrada, db=Depends(get_db)):
    """Adiciona credito a maquina."""
    return inserir_credito(db, entrada.valor)


@router.post("/troco", response_model=TrocoResposta)
def solicitar_troco(db=Depends(get_db)):
    """Devolve o credito acumulado."""
    return devolver_troco(db)
