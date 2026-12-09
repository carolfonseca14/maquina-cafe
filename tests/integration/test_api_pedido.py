"""Testes de integracao das rotas de pedidos."""

def test_fluxo_de_criacao_consulta_e_cancelamento(client):
    credito = client.post("/credito", json={"valor": 10})
    assert credito.status_code == 200

    resposta = client.post(
        "/pedidos",
        json={"produto_id": 4, "acucar": 2},
    )
    assert resposta.status_code == 201
    pedido = resposta.json()
    assert pedido["status"] == "EM_PREPARO"
    assert pedido["preco"] == 6.5

    consulta = client.get(f"/pedidos/{pedido['id']}")
    assert consulta.status_code == 200

    cancelamento = client.post(
        f"/pedidos/{pedido['id']}/cancelar"
    )
    assert cancelamento.status_code == 200
    assert cancelamento.json()["status"] == "CANCELADO"
    assert cancelamento.json()["credito"] == 10.0


def test_pedido_com_acucar_fora_do_limite_retorna_400(client):
    resposta = client.post(
        "/pedidos",
        json={"produto_id": 4, "acucar": 4},
    )
    assert resposta.status_code == 400


def test_pedido_sem_credito_retorna_402(client):
    resposta = client.post(
        "/pedidos",
        json={"produto_id": 4, "acucar": 0},
    )
    assert resposta.status_code == 402


def test_pedido_com_produto_inexistente_retorna_404(client):
    resposta = client.post(
        "/pedidos",
        json={"produto_id": 99, "acucar": 0},
    )
    assert resposta.status_code == 404


def test_segundo_pedido_com_maquina_ocupada_retorna_409(client):
    client.post("/credito", json={"valor": 20})

    primeiro = client.post(
        "/pedidos",
        json={"produto_id": 4, "acucar": 0},
    )
    assert primeiro.status_code == 201

    segundo = client.post(
        "/pedidos",
        json={"produto_id": 1, "acucar": 0},
    )
    assert segundo.status_code == 409
    assert segundo.json()["erro"] == "MAQUINA_OCUPADA"


def test_consulta_de_pedido_inexistente_retorna_404(client):
    resposta = client.get("/pedidos/999")
    assert resposta.status_code == 404


def test_cancelamento_de_pedido_inexistente_retorna_404(client):
    resposta = client.post("/pedidos/999/cancelar")
    assert resposta.status_code == 404
