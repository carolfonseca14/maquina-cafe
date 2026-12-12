"""Fluxo conjunto: executado quando as rotas de cliente estiverem disponíveis."""
import pytest
from app import config
from app.main import app
from app.repositories.maquina_repo import MaquinaRepository

ROTAS_CLIENTE = {"/produtos", "/status", "/credito", "/troco", "/pedidos", "/pedidos/{id}"}

def exigir_cliente():
    """Adia o teste se as rotas de cliente ainda não estiverem integradas."""
    rotas = set(app.openapi()["paths"])

    rotas_necessarias = {
        "/produtos",
        "/status",
        "/credito",
        "/troco",
        "/pedidos",
    }

    consulta_pedido = any(
        rota.startswith("/pedidos/{") and rota.endswith("}")
        for rota in rotas
    )

    if not rotas_necessarias.issubset(rotas) or not consulta_pedido:
        pytest.skip(
            "Aguardando integração das rotas de cliente da integrante A"
        )

def test_fluxo_da_maquina(client, relogio_falso):
    exigir_cliente()
    assert client.get("/produtos").status_code == 200
    assert client.post("/credito", json={"valor": 10}).status_code == 200
    pedido = client.post("/pedidos", json={"produto_id": 4, "acucar": 2})
    assert pedido.status_code == 201, pedido.text
    status = client.get("/status")
    assert status.status_code == 200, status.text
    assert status.json()["credito"] == 3.5
    assert client.post("/pedidos", json={"produto_id": 1, "acucar": 0}).status_code == 409
    relogio_falso.avancar(12)
    assert client.get(f"/pedidos/{pedido.json()['id']}").json()["status"] == "CONCLUIDO"
    assert client.post("/troco").json()["valorDevolvido"] == 3.5
    assert client.get("/operador/estoque").status_code == 401
    login = client.post("/operador/login", json={"usuario": config.OPERADOR_USUARIO, "senha": config.OPERADOR_SENHA})
    headers = {"Authorization": "Bearer " + login.json()["token"]}
    estoque = client.get("/operador/estoque", headers=headers).json()["reservatorios"]
    agua = next(item for item in estoque if item["item"] == "agua")
    assert agua["atual"] == 1960
    assert client.post("/operador/manutencao", headers=headers, json={"acao": "entrar"}).status_code == 200
    assert client.post("/operador/estoque/reabastecer", headers=headers, json={"item": "agua", "quantidade": 40}).status_code == 200
    assert client.post("/operador/limpeza", headers=headers).status_code == 200
    assert client.post("/operador/manutencao", headers=headers, json={"acao": "sair"}).json()["estado"] == "PRONTA"
    relatorio = client.get("/operador/relatorio?inicio=2026-03-10&fim=2026-03-10", headers=headers).json()
    assert relatorio["quantidadeTotal"] == 1
    assert relatorio["faturamentoTotal"] == 6.5

def test_limpeza_apos_trigesimo_preparo(client, db_session, relogio_falso):
    exigir_cliente()
    maquina = MaquinaRepository(db_session).obter()
    maquina.preparos_desde_limpeza = 29
    db_session.commit()
    assert client.post("/credito", json={"valor": 10}).status_code == 200
    pedido = client.post("/pedidos", json={"produto_id": 1, "acucar": 0})
    assert pedido.status_code == 201, pedido.text
    relogio_falso.avancar(5)
    assert client.get("/status").json()["estado"] == "AGUARDANDO_LIMPEZA"
    assert client.post("/pedidos", json={"produto_id": 1, "acucar": 0}).status_code == 503
    token = client.post("/operador/login", json={"usuario": config.OPERADOR_USUARIO, "senha": config.OPERADOR_SENHA}).json()["token"]
    h = {"Authorization": "Bearer " + token}
    assert client.post("/operador/manutencao", headers=h, json={"acao": "entrar"}).status_code == 200
    assert client.post("/operador/manutencao", headers=h, json={"acao": "sair"}).json()["estado"] == "AGUARDANDO_LIMPEZA"
    assert client.post("/operador/manutencao", headers=h, json={"acao": "entrar"}).status_code == 200
    assert client.post("/operador/limpeza", headers=h).json()["preparosDesdeLimpeza"] == 0
    assert client.post("/operador/manutencao", headers=h, json={"acao": "sair"}).json()["estado"] == "PRONTA"