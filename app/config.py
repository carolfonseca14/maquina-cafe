"""Configurações da aplicação."""
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./maquina.db")
OPERADOR_USUARIO = os.getenv("OPERADOR_USUARIO", "admin")
OPERADOR_SENHA = os.getenv("OPERADOR_SENHA", "admin123")

LIMITE_PREPAROS_LIMPEZA = 30
CREDITO_MAXIMO_CENTAVOS = 5000
VALORES_ACEITOS_CENTAVOS = {50, 100, 200, 500, 1000, 2000}
PORCAO_ACUCAR_G = 5
