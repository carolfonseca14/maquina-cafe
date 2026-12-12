# Relatório de qualidade — Máquina de Café

## 1. Identificação da análise

A análise foi realizada em **12 de dezembro de 2026**, considerando como
versão de referência o commit:

Após essa versão, a codificação dos arquivos foi ajustada para permitir
a execução completa das análises do Radon. Assim, o commit identifica a
versão de referência, mas não necessariamente inclui essas alterações
locais de codificação.

Os testes foram executados em ambiente Windows, com Python 3.14.7,
pytest 9.2.0 e pytest-cov 7.1.0.

## 2. Testes automatizados

Foram coletados e executados **79 testes**, com o seguinte resultado:

| Resultado | Quantidade |
|---|---:|
| Aprovados | 79 |
| Falhos | 0 |
| Ignorados | 0 |
| Avisos | 1 |

Dos testes executados, **48 são unitários** e **31 são de integração**.
Os testes de integração verificam o funcionamento das rotas da API e
incluem o fluxo completo envolvendo as funcionalidades do cliente e do
operador.

A cobertura total registrada foi de **97%**, acima do mínimo de 75%
exigido no projeto. A ferramenta considerou 486 instruções, das quais
14 não foram cobertas na execução apresentada.

### Cobertura por módulo

Alguns resultados registrados foram:

| Módulo | Cobertura |
|---|---:|
| `app/api/routes_cliente.py` | 100% |
| `app/api/routes_operador.py` | 100% |
| `app/services/cliente_service.py` | 100% |
| `app/services/pedido_service.py` | 100% |
| `app/services/auth_service.py` | 100% |
| `app/services/operador_service.py` | 97% |
| `app/services/relatorio_service.py` | 100% |
| `app/api/schemas_operador.py` | 93% |
| `app/database.py` | 64% |
| `app/main.py` | 76% |
| `app/relogio.py` | 67% |

A cobertura mostra quais trechos foram executados pelos testes, mas não
garante, por si só, que todos os comportamentos e combinações possíveis
foram verificados.

Os resultados acima correspondem à execução apresentada antes do ajuste
de codificação. Recomenda-se executar novamente os testes e a cobertura
após o ajuste e atualizar os números caso haja alguma diferença.

### Critérios de teste

Foram utilizados testes unitários e de integração, incluindo casos de
entradas válidas e inválidas, verificação de limites e mudanças de
estado, além da execução de fluxos que combinam operações do cliente e
do operador.

Os arquivos de teste estão relacionados às seguintes funcionalidades:

| Regras | Funcionalidades | Arquivos de teste relacionados |
|---|---|---|
| RN01 e RN06 | Crédito e troco | `test_credito_service.py` e `test_api_credito.py` |
| RN02 a RN05 | Criação, consulta, preparo e cancelamento de pedidos | `test_pedido_service.py` e `test_api_pedido.py` |
| RN07 e RN08 | Limpeza e manutenção | `test_operador_service.py` e `test_fluxo_completo.py` |
| RN09 e RN10 | Estoque, reabastecimento, cardápio e preço | `test_operador_service.py`, `test_api_operador.py`, `test_cliente_service.py` e `test_api_cliente.py` |
| RN11 | Autenticação do operador | `test_auth_service.py` e `test_api_operador.py` |
| RN12 | Relatório de vendas | `test_relatorio_service.py` e `test_api_operador.py` |

A tabela associa os arquivos às funcionalidades relacionadas. A lista
completa de cenários efetivamente cobertos pode ser consultada no
conteúdo de cada arquivo de teste.

Durante a execução, foi apresentado um aviso de depreciação relacionado
ao uso de `httpx` pelo `TestClient` do Starlette. Esse aviso não impediu
a execução dos testes nem provocou falhas.

## 3. Análise estática com Pylint

O Pylint atribuiu ao código a nota **9,18/10**, considerando o comando
executado com a verificação `too-few-public-methods` desativada.

Os principais apontamentos foram:

- Ausência de docstrings em algumas classes e funções;
- Linhas acima do limite configurado de 100 caracteres;
- Ausência de quebra de linha ao final de alguns arquivos;
- Quebras de linha excedentes em alguns arquivos `__init__.py`;
- Trechos semelhantes entre os serviços de cliente e de pedido;
- Importações sinalizadas como não utilizadas;
- Nome `SessionLocal` fora da convenção indicada pelo Pylint.

O Pylint informou que a nota ficou abaixo do limite configurado de
**10/10**. Os resultados representam a execução apresentada; não há,
nesse registro, uma segunda medição que demonstre correções posteriores
ou permita comparar uma nota antes e depois.

Os avisos devem ser avaliados antes de alterar o código. Por exemplo,
uma importação sinalizada como não utilizada pode ter uma função na
inicialização dos modelos e deve ser verificada antes de sua remoção.

## 4. Complexidade ciclomática — Radon

Após o ajuste da codificação dos arquivos, o Radon analisou **93 blocos**,
incluindo funções, métodos e classes. A complexidade ciclomática média
foi **1,67**, com classificação **A**.

As funções com maiores valores observados foram:

| Função | Arquivo | Complexidade | Classificação |
|---|---|---:|---|
| `criar_pedido` | `app/services/pedido_service.py` | 9 | B |
| `reabastecer` | `app/services/operador_service.py` | 7 | B |
| `alterar_preco` | `app/services/operador_service.py` | 6 | B |
| `alterar_manutencao` | `app/services/operador_service.py` | 6 | B |
| `inserir_credito` | `app/services/cliente_service.py` | 5 | A |
| `gerar_relatorio` | `app/services/relatorio_service.py` | 5 | A |

A função `criar_pedido` apresentou o maior valor observado. Os
resultados indicam quais funções podem receber atenção prioritária em
uma revisão, considerando também a clareza e as regras que implementam.

A primeira tentativa de análise havia apresentado erros `U+FEFF` em
vários arquivos. Após o ajuste de codificação, a nova execução não
apresentou esses erros.

## 5. Índice de manutenibilidade — Radon

O índice de manutenibilidade foi calculado por arquivo. Todos os
arquivos listados na execução receberam classificação **A**.

Alguns resultados foram:

| Arquivo | Índice | Classificação |
|---|---:|---|
| `app/services/operador_service.py` | 38,55 | A |
| `app/services/cliente_service.py` | 48,13 | A |
| `app/repositories/pedido_repo.py` | 57,37 | A |
| `app/api/schemas_operador.py` | 57,49 | A |
| `app/services/pedido_service.py` | 57,63 | A |
| `app/erros.py` | 58,79 | A |
| `app/services/auth_service.py` | 59,28 | A |
| `app/services/maquina_service.py` | 59,35 | A |
| `app/dominio.py` | 59,35 | A |
| `app/services/relatorio_service.py` | 60,92 | A |
| `app/seed.py` | 69,07 | A |
| `app/repositories/token_repo.py` | 71,18 | A |

Os demais arquivos listados na execução receberam índice **100,00**,
também com classificação A.

O índice é uma medida de apoio à avaliação do código e não substitui a
revisão da arquitetura, das regras de negócio e dos testes.
