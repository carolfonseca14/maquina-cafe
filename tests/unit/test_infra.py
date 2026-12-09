"""Testes da infraestrutura."""
from datetime import timedelta
from app.dominio import EstadoMaquina, StatusPedido, consumo_do_pedido
from app.models import Pedido
from app.repositories.maquina_repo import MaquinaRepository
from app.repositories.produto_repo import ProdutoRepository
from app.repositories.reservatorio_repo import ReservatorioRepository
from app.services.maquina_service import sincronizar_preparo

def test_banco_inicia_com_cinco_produtos_e_reservatorios_cheios(db_session):
    assert len(ProdutoRepository(db_session).listar()) == 5
    niveis = ReservatorioRepository(db_session).niveis()
    assert niveis == {
        "agua": 2000, "cafe": 500, "leite": 1000,
        "chocolate": 400, "acucar": 300, "copos": 50
    }
    assert MaquinaRepository(db_session).obter().estado == EstadoMaquina.PRONTA.value

def test_consumo_do_cappuccino_com_2_porcoes(db_session):
    cappuccino = ProdutoRepository(db_session).buscar(4)
    assert consumo_do_pedido(cappuccino, 2) == {
        "agua": 40, "cafe": 8, "leite": 100,
        "chocolate": 5, "acucar": 10, "copos": 1
    }

def test_sincronizar_conclui_pedido_apos_tempo(db_session, relogio_falso):
    maquina = MaquinaRepository(db_session).obter()
    maquina.estado = EstadoMaquina.PREPARANDO.value
    inicio = relogio_falso.agora()

    pedido = Pedido(
        produto_id=4, produto_nome="Cappuccino",
        acucar=0, preco_centavos=650,
        status=StatusPedido.EM_PREPARO.value,
        criado_em=inicio,
        previsao_termino=inicio + timedelta(seconds=12)
    )
    db_session.add(pedido)
    db_session.commit()

    relogio_falso.avancar(11)
    assert sincronizar_preparo(db_session).estado == EstadoMaquina.PREPARANDO.value

    relogio_falso.avancar(1)
    maquina = sincronizar_preparo(db_session)
    assert maquina.estado == EstadoMaquina.PRONTA.value
    assert maquina.preparos_desde_limpeza == 1
    assert pedido.status == StatusPedido.CONCLUIDO.value
