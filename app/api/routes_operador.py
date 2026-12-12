"""Rotas HTTP do operador."""
from datetime import date
from fastapi import APIRouter, Depends
from app.api.deps import exigir_operador
from app.api.schemas_operador import LoginEntrada, ReabastecimentoEntrada, PrecoEntrada, ManutencaoEntrada
from app.database import get_db
from app.services import auth_service, operador_service, relatorio_service

router = APIRouter(prefix="/operador", tags=["Operador"])
protegida = [Depends(exigir_operador)]

@router.post("/login")
def login(dados: LoginEntrada, db=Depends(get_db)):
    """Autentica e devolve um token."""
    return {"token": auth_service.login(db, dados.usuario, dados.senha), "tipo": "Bearer"}

@router.get("/estoque", dependencies=protegida)
def estoque(db=Depends(get_db)):
    """Consulta reservatórios."""
    return operador_service.consultar_estoque(db)

@router.post("/estoque/reabastecer", dependencies=protegida)
def reabastecer(dados: ReabastecimentoEntrada, db=Depends(get_db)):
    """Reabastece um reservatório."""
    return operador_service.reabastecer(db, dados.item, dados.quantidade)

@router.put("/produtos/{produto_id}/preco", dependencies=protegida)
def alterar_preco(produto_id: int, dados: PrecoEntrada, db=Depends(get_db)):
    """Altera o preço de uma bebida."""
    return operador_service.alterar_preco(db, produto_id, dados.preco)

@router.post("/manutencao", dependencies=protegida)
def manutencao(dados: ManutencaoEntrada, db=Depends(get_db)):
    """Entra ou sai de manutenção."""
    return operador_service.alterar_manutencao(db, dados.acao)

@router.post("/limpeza", dependencies=protegida)
def limpeza(db=Depends(get_db)):
    """Registra limpeza."""
    return operador_service.registrar_limpeza(db)

@router.get("/relatorio", dependencies=protegida)
def relatorio(inicio: date, fim: date, db=Depends(get_db)):
    """Retorna o relatório de um período inclusivo."""
    return relatorio_service.gerar_relatorio(db, inicio, fim)