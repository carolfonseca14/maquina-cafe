"""Popula o banco na primeira execução."""
from app.dominio import EstadoMaquina
from app.models import Maquina, Produto, Reservatorio

PRODUTOS_INICIAIS = [
    (1, "Café expresso", 40, 8, 0, 0, 5, 400),
    (2, "Café longo", 120, 8, 0, 0, 8, 450),
    (3, "Café com leite", 40, 8, 150, 0, 10, 600),
    (4, "Cappuccino", 40, 8, 100, 5, 12, 650),
    (5, "Chocolate quente", 50, 0, 120, 30, 12, 700),
]

RESERVATORIOS_INICIAIS = [
    ("agua", 2000, 400),
    ("cafe", 500, 100),
    ("leite", 1000, 200),
    ("chocolate", 400, 80),
    ("acucar", 300, 60),
    ("copos", 50, 10),
]

def popular_dados_iniciais(db) -> None:
    """Cria dados iniciais se ainda não existirem."""
    if db.get(Maquina, 1) is not None:
        return

    for pid, nome, agua, cafe, leite, choc, tempo, preco in PRODUTOS_INICIAIS:
        db.add(Produto(
            id=pid, nome=nome, agua_ml=agua, cafe_g=cafe,
            leite_ml=leite, chocolate_g=choc,
            tempo_preparo_s=tempo, preco_centavos=preco
        ))

    for item, capacidade, alerta in RESERVATORIOS_INICIAIS:
        db.add(Reservatorio(
            item=item, atual=capacidade,
            capacidade=capacidade, limite_alerta=alerta
        ))

    db.add(Maquina(
        id=1, estado=EstadoMaquina.PRONTA.value,
        credito_centavos=0, preparos_desde_limpeza=0
    ))
    db.commit()
