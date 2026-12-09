"""Relógio da aplicação, substituível nos testes."""
from datetime import datetime

def agora() -> datetime:
    """Retorna a data e hora atual."""
    return datetime.now()
