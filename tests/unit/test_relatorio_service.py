"""Testa o relatório e os limites de datas."""
from datetime import date, datetime
import pytest
from app.erros import DadosInvalidos
from app.models import Pedido
from app.services.relatorio_service import gerar_relatorio

def inserir(db, nome, preco, status, data):
    db.add(Pedido(produto_id=1, produto_nome=nome, acucar=0, preco_centavos=preco,
                  status=status, criado_em=data, previsao_termino=data))
    db.commit()

def test_relatorio_periodo_e_cancelados(db_session):
    inserir(db_session, "Cappuccino", 650, "CONCLUIDO", datetime(2026, 3, 1))
    inserir(db_session, "Cappuccino", 650, "CONCLUIDO", datetime(2026, 3, 31, 23, 59, 59, 999999))
    inserir(db_session, "Café expresso", 400, "CONCLUIDO", datetime(2026, 3, 15))
    inserir(db_session, "Cancelado", 999, "CANCELADO", datetime(2026, 3, 15))
    inserir(db_session, "Fora", 999, "CONCLUIDO", datetime(2026, 4, 1))
    resultado = gerar_relatorio(db_session, date(2026, 3, 1), date(2026, 3, 31))
    assert resultado["quantidadeTotal"] == 3
    assert resultado["faturamentoTotal"] == 17.0
    assert {g["produto"]: g["quantidade"] for g in resultado["porBebida"]} == {"Cappuccino": 2, "Café expresso": 1}

def test_relatorio_vazio_e_datas_invalidas(db_session):
    data = date(2026, 3, 1)
    assert gerar_relatorio(db_session, data, data)["porBebida"] == []
    with pytest.raises(DadosInvalidos):
        gerar_relatorio(db_session, date(2026, 4, 1), data)

def test_usa_preco_da_venda(db_session):
    inserir(db_session, "Cappuccino", 650, "CONCLUIDO", datetime(2026, 3, 15))
    from app.services.operador_service import alterar_preco
    alterar_preco(db_session, 4, 9)
    assert gerar_relatorio(db_session, date(2026, 3, 1), date(2026, 3, 31))["faturamentoTotal"] == 6.5