"""Testes HTTP das rotas do operador."""
import pytest
from app import config
from app.repositories.reservatorio_repo import ReservatorioRepository

@pytest.fixture
def headers_operador(client):
    resposta = client.post("/operador/login", json={"usuario": config.OPERADOR_USUARIO, "senha": config.OPERADOR_SENHA})
    assert resposta.status_code == 200
    return {"Authorization": "Bearer " + resposta.json()["token"]}

def test_login_incorreto(client):
    resposta = client.post("/operador/login", json={"usuario": "desconhecido", "senha": "errada"})
    assert resposta.status_code == 401
    assert resposta.json()["erro"] == "CREDENCIAIS_INVALIDAS"

def test_estoque_sem_token_e_token_invalido(client):
    for headers in ({}, {"Authorization": "Bearer invalido"}):
        resposta = client.get("/operador/estoque", headers=headers)
        assert resposta.status_code == 401
        assert resposta.json()["erro"] == "NAO_AUTORIZADO"

def test_fluxo_operador(client, db_session, headers_operador):
    h = headers_operador
    assert len(client.get("/operador/estoque", headers=h).json()["reservatorios"]) == 6
    assert client.post("/operador/estoque/reabastecer", headers=h, json={"item":"agua", "quantidade":1}).status_code == 409
    assert client.post("/operador/manutencao", headers=h, json={"acao":"entrar"}).status_code == 200
    assert client.post("/operador/manutencao", headers=h, json={"acao":"entrar"}).status_code == 409
    agua = ReservatorioRepository(db_session).buscar("agua")
    agua.atual = 1999
    db_session.commit()
    assert client.post("/operador/estoque/reabastecer", headers=h, json={"item":"agua", "quantidade":2}).status_code == 422
    assert client.post("/operador/estoque/reabastecer", headers=h, json={"item":"agua", "quantidade":1}).json()["atual"] == 2000
    assert client.post("/operador/estoque/reabastecer", headers=h, json={"item":"suco", "quantidade":1}).status_code == 404
    assert client.post("/operador/estoque/reabastecer", headers=h, json={"item":"agua", "quantidade":0}).status_code == 400
    assert client.put("/operador/produtos/1/preco", headers=h, json={"preco":5}).json()["preco"] == 5
    assert client.put("/operador/produtos/99/preco", headers=h, json={"preco":5}).status_code == 404
    assert client.put("/operador/produtos/1/preco", headers=h, json={"preco":0}).status_code == 400
    assert client.post("/operador/limpeza", headers=h).status_code == 200
    assert client.post("/operador/manutencao", headers=h, json={"acao":"sair"}).json()["estado"] == "PRONTA"
    assert client.post("/operador/limpeza", headers=h).status_code == 409

def test_relatorio_http(client, headers_operador):
    h = headers_operador
    assert client.get("/operador/relatorio?inicio=2026-03-01&fim=2026-03-31", headers=h).json()["quantidadeTotal"] == 0
    assert client.get("/operador/relatorio?inicio=2026-04-01&fim=2026-03-01", headers=h).status_code == 400
    assert client.get("/operador/relatorio?inicio=invalido&fim=2026-03-01", headers=h).status_code == 400
    assert client.get("/operador/relatorio?inicio=2026-03-01&fim=2026-03-31").status_code == 401