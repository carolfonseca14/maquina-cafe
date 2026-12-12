"""Testes de integracao das rotas de credito e troco."""
import pytest


@pytest.mark.parametrize("valor", [0.5, 1, 2, 5, 10, 20])
def test_api_aceita_valores_permitidos(client, valor):
    resposta = client.post("/credito", json={"valor": valor})

    assert resposta.status_code == 200
    assert resposta.json()["credito"] == valor


@pytest.mark.parametrize("valor", [0.3, 3, 0, -1, 100])
def test_api_rejeita_valores_nao_permitidos(client, valor):
    resposta = client.post("/credito", json={"valor": valor})

    assert resposta.status_code == 400
    assert resposta.json()["erro"] == "VALOR_NAO_ACEITO"


def test_api_rejeita_credito_acima_do_limite(client):
    client.post("/credito", json={"valor": 20})
    client.post("/credito", json={"valor": 20})
    resposta = client.post("/credito", json={"valor": 10})

    assert resposta.status_code == 200
    assert resposta.json()["credito"] == 50

    resposta = client.post("/credito", json={"valor": 0.5})

    assert resposta.status_code == 400
    assert resposta.json()["erro"] == "CREDITO_LIMITE_EXCEDIDO"

    status = client.get("/status").json()
    assert status["credito"] == 50.0


def test_api_rejeita_corpo_sem_valor(client):
    resposta = client.post("/credito", json={})

    assert resposta.status_code == 400


def test_api_rejeita_valor_em_texto(client):
    resposta = client.post("/credito", json={"valor": "cinco"})

    assert resposta.status_code == 400


def test_api_devolve_troco_e_zera_credito(client):
    client.post("/credito", json={"valor": 2})
    client.post("/credito", json={"valor": 1})
    client.post("/credito", json={"valor": 0.5})

    resposta = client.post("/troco")

    assert resposta.status_code == 200
    assert resposta.json() == {
        "valorDevolvido": 3.5,
        "credito": 0.0,
    }

    assert client.get("/status").json()["credito"] == 0.0


def test_api_devolve_zero_quando_nao_ha_credito(client):
    resposta = client.post("/troco")

    assert resposta.status_code == 200
    assert resposta.json() == {
        "valorDevolvido": 0.0,
        "credito": 0.0,
    }
