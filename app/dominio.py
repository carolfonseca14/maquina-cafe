"""Enums e funções puras do domínio."""
from enum import Enum
from app import config

class EstadoMaquina(str, Enum):
    """Estados possíveis da máquina."""
    PRONTA = "PRONTA"
    PREPARANDO = "PREPARANDO"
    AGUARDANDO_LIMPEZA = "AGUARDANDO_LIMPEZA"
    MANUTENCAO = "MANUTENCAO"

class StatusPedido(str, Enum):
    """Status possíveis de um pedido."""
    EM_PREPARO = "EM_PREPARO"
    CONCLUIDO = "CONCLUIDO"
    CANCELADO = "CANCELADO"

ITENS_ESTOQUE = ("agua", "cafe", "leite", "chocolate", "acucar", "copos")

def consumo_do_pedido(produto, acucar: int) -> dict:
    """Calcula o consumo de cada reservatório."""
    return {
        "agua": produto.agua_ml,
        "cafe": produto.cafe_g,
        "leite": produto.leite_ml,
        "chocolate": produto.chocolate_g,
        "acucar": acucar * config.PORCAO_ACUCAR_G,
        "copos": 1,
    }

def reais_para_centavos(valor: float) -> int:
    """Converte reais para centavos."""
    return int(round(valor * 100))

def centavos_para_reais(centavos: int) -> float:
    """Converte centavos para reais."""
    return round(centavos / 100, 2)
