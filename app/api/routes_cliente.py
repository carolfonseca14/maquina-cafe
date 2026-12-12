"""Rotas da API utilizadas pelo cliente."""

from fastapi import APIRouter, Depends

from app.api.schemas_cliente import (
    ProdutoResposta,
    StatusResposta,
    CreditoEntrada,
    CreditoResposta,
    TrocoResposta,
    PedidoEntrada,
    PedidoResposta,
    PedidoCanceladoResposta,
)
from app.database import get_db
from app.services.cliente_service import (
    listar_cardapio,
    obter_status,
    inserir_credito,
    devolver_troco,
)
from app.services.pedido_service import (
    criar_pedido,
    consultar_pedido,
    cancelar_pedido,
)

router = APIRouter(tags=["Cliente"])


@router.get("/produtos", response_model=list[ProdutoResposta])
def rota_listar_produtos(db=Depends(get_db)):
    return listar_cardapio(db)


@router.get("/status", response_model=StatusResposta)
def rota_obter_status(db=Depends(get_db)):
    return obter_status(db)


@router.post("/credito", response_model=CreditoResposta)
def rota_inserir_credito(dados: CreditoEntrada, db=Depends(get_db)):
    return inserir_credito(db, dados.valor)


@router.post("/troco", response_model=TrocoResposta)
def rota_devolver_troco(db=Depends(get_db)):
    return devolver_troco(db)


@router.post(
    "/pedidos",
    status_code=201,
    response_model=PedidoResposta,
)
def rota_criar_pedido(dados: PedidoEntrada, db=Depends(get_db)):
    return criar_pedido(db, dados.produto_id, dados.acucar)


@router.get(
    "/pedidos/{pedido_id}",
    response_model=PedidoResposta,
)
def rota_consultar_pedido(pedido_id: int, db=Depends(get_db)):
    return consultar_pedido(db, pedido_id)


@router.post(
    "/pedidos/{pedido_id}/cancelar",
    response_model=PedidoCanceladoResposta,
)
def rota_cancelar_pedido(pedido_id: int, db=Depends(get_db)):
    return cancelar_pedido(db, pedido_id)
