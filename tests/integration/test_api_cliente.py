"""Testes de integracao das rotas GET do cliente."""


def test_get_produtos_retorna_cardapio_completo(client):
    resposta = client.get("/produtos")

    assert resposta.status_code == 200

    produtos = resposta.json()
    assert len(produtos) == 5

    assert produtos[0] == {
        "id": 1,
        "nome": "Café expresso",
        "preco": 4.0,
        "tempoPreparo": 5,
        "disponivel": True,
    }

    assert all(produto["disponivel"] for produto in produtos)


def test_get_status_retorna_estado_inicial(client):
    resposta = client.get("/status")

    assert resposta.status_code == 200
    assert resposta.json() == {
        "estado": "PRONTA",
        "credito": 0.0,
        "preparosDesdeLimpeza": 0,
    }
