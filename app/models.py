"""Modelos ORM (tabelas do banco)."""
from datetime import datetime
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base

class Produto(Base):
    """Bebida do cardápio e sua receita."""
    __tablename__ = "produtos"
    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(50))
    agua_ml: Mapped[int]
    cafe_g: Mapped[int]
    leite_ml: Mapped[int]
    chocolate_g: Mapped[int]
    tempo_preparo_s: Mapped[int]
    preco_centavos: Mapped[int]

class Reservatorio(Base):
    """Reservatório de estoque."""
    __tablename__ = "reservatorios"
    item: Mapped[str] = mapped_column(String(20), primary_key=True)
    atual: Mapped[int]
    capacidade: Mapped[int]
    limite_alerta: Mapped[int]

class Maquina(Base):
    """Estado único da máquina."""
    __tablename__ = "maquina"
    id: Mapped[int] = mapped_column(primary_key=True)
    estado: Mapped[str] = mapped_column(String(30))
    credito_centavos: Mapped[int]
    preparos_desde_limpeza: Mapped[int]

class Pedido(Base):
    """Pedido de bebida."""
    __tablename__ = "pedidos"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    produto_id: Mapped[int]
    produto_nome: Mapped[str] = mapped_column(String(50))
    acucar: Mapped[int]
    preco_centavos: Mapped[int]
    status: Mapped[str] = mapped_column(String(20))
    criado_em: Mapped[datetime]
    previsao_termino: Mapped[datetime]

class TokenOperador(Base):
    """Token de acesso do operador."""
    __tablename__ = "tokens_operador"
    token: Mapped[str] = mapped_column(String(64), primary_key=True)
    criado_em: Mapped[datetime]
