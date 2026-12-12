"""Regras de estoque, preço, manutenção e limpeza."""
from decimal import Decimal, InvalidOperation
from app import config
from app.dominio import EstadoMaquina, centavos_para_reais
from app.erros import DadosInvalidos, NaoEncontrado, Conflito, AcimaDaCapacidade
from app.repositories.reservatorio_repo import ReservatorioRepository
from app.repositories.produto_repo import ProdutoRepository
from app.services.maquina_service import sincronizar_preparo

def _dados_reservatorio(reservatorio):
    return {"item": reservatorio.item, "atual": reservatorio.atual,
            "capacidade": reservatorio.capacidade,
            "nivelBaixo": reservatorio.atual < reservatorio.limite_alerta}

def consultar_estoque(db):
    """Lista os níveis e alertas dos reservatórios."""
    sincronizar_preparo(db)
    return {"reservatorios": [_dados_reservatorio(r) for r in ReservatorioRepository(db).listar()]}

def reabastecer(db, item, quantidade):
    """Acrescenta unidades sem ultrapassar a capacidade."""
    maquina = sincronizar_preparo(db)
    if not isinstance(quantidade, int) or isinstance(quantidade, bool) or quantidade <= 0:
        raise DadosInvalidos("A quantidade deve ser um inteiro positivo.")
    reservatorio = ReservatorioRepository(db).buscar(item)
    if reservatorio is None:
        raise NaoEncontrado("Item não encontrado.", codigo="ITEM_NAO_ENCONTRADO")
    if maquina.estado != EstadoMaquina.MANUTENCAO.value:
        raise Conflito("A máquina deve estar em manutenção.", codigo="ESTADO_INVALIDO")
    disponivel = reservatorio.capacidade - reservatorio.atual
    if quantidade > disponivel:
        raise AcimaDaCapacidade(f"Quantidade acima da capacidade; máximo que cabe: {disponivel}.")
    reservatorio.atual += quantidade
    db.commit()
    return _dados_reservatorio(reservatorio)

def alterar_preco(db, produto_id, preco):
    """Atualiza o preço de um produto em centavos."""
    sincronizar_preparo(db)
    try:
        valor = Decimal(str(preco))
        if not valor.is_finite() or valor <= 0 or valor * 100 != (valor * 100).to_integral_value():
            raise ValueError
        centavos = int(valor * 100)
    except (ValueError, InvalidOperation):
        raise DadosInvalidos("Preço deve ser positivo e ter no máximo duas casas decimais.") from None
    produto = ProdutoRepository(db).buscar(produto_id)
    if produto is None:
        raise NaoEncontrado("Produto não encontrado.", codigo="PRODUTO_NAO_ENCONTRADO")
    produto.preco_centavos = centavos
    db.commit()
    return {"id": produto.id, "nome": produto.nome, "preco": centavos_para_reais(centavos)}

def alterar_manutencao(db, acao):
    """Entra ou sai de manutenção conforme o estado atual."""
    maquina = sincronizar_preparo(db)
    if acao == "entrar":
        if maquina.estado not in (EstadoMaquina.PRONTA.value, EstadoMaquina.AGUARDANDO_LIMPEZA.value):
            raise Conflito("Não é possível entrar em manutenção neste estado.", codigo="ESTADO_INVALIDO")
        maquina.estado = EstadoMaquina.MANUTENCAO.value
    elif acao == "sair":
        if maquina.estado != EstadoMaquina.MANUTENCAO.value:
            raise Conflito("A máquina não está em manutenção.", codigo="ESTADO_INVALIDO")
        maquina.estado = (EstadoMaquina.AGUARDANDO_LIMPEZA.value
                          if maquina.preparos_desde_limpeza >= config.LIMITE_PREPAROS_LIMPEZA
                          else EstadoMaquina.PRONTA.value)
    else:
        raise DadosInvalidos("Ação deve ser entrar ou sair.")
    db.commit()
    return {"estado": maquina.estado}

def registrar_limpeza(db):
    """Registra a limpeza e zera o contador."""
    maquina = sincronizar_preparo(db)
    if maquina.estado != EstadoMaquina.MANUTENCAO.value:
        raise Conflito("A limpeza exige manutenção.", codigo="ESTADO_INVALIDO")
    maquina.preparos_desde_limpeza = 0
    db.commit()
    return {"estado": maquina.estado, "preparosDesdeLimpeza": 0}