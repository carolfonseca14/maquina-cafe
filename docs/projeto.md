# Documento de Projeto — Máquina de Café

## 1. Visão geral

O projeto Máquina de Café consiste no desenvolvimento de uma API para
simular o funcionamento de uma máquina automática de bebidas.

A aplicação permite consultar o cardápio e o estado da máquina,
inserir crédito, solicitar bebidas, consultar pedidos e cancelar
pedidos em preparo. Também possui funcionalidades administrativas
para controle de estoque, manutenção, limpeza e consulta de vendas.

A API foi desenvolvida em Python utilizando FastAPI, com persistência
em banco de dados SQLite e testes automatizados com pytest.

## 2. Arquitetura em camadas

A aplicação foi organizada em camadas para separar as responsabilidades
e facilitar a manutenção do código.

### 2.1 API — Controllers

Localizada em `app/api/`, é responsável por receber as requisições HTTP,
validar os dados de entrada e retornar as respostas ao cliente.

Os controllers não devem concentrar as regras de negócio. Eles encaminham
as operações para os serviços correspondentes.

### 2.2 Services — Regras de negócio

Localizada em `app/services/`, contém as regras e operações do sistema,
como criação de pedidos, controle de crédito, validação de estoque e
gerenciamento dos estados da máquina.

Essa separação evita que as regras de negócio fiquem misturadas com
detalhes de comunicação HTTP.

### 2.3 Repositories — Persistência

Localizada em `app/repositories/`, é responsável pelo acesso e pelas
consultas ao banco de dados.

Os repositories disponibilizam métodos para buscar, adicionar e consultar
as entidades utilizadas pelos serviços.

### 2.4 Models e banco de dados

Os modelos representam as entidades persistidas, como produtos,
reservatórios, máquina, pedidos e tokens de operador.

O SQLite é utilizado para armazenar os dados e permitir sua recuperação
entre execuções da aplicação.

## 3. Padrão de projeto aplicado — Repository

### Problema identificado

Sem uma camada específica de persistência, os serviços precisariam
concentrar tanto as regras de negócio quanto as consultas ao banco.
Isso aumentaria o acoplamento e dificultaria a manutenção e os testes.

### Aplicação

Foi utilizado o padrão Repository, com classes responsáveis pelo acesso
aos dados de cada entidade, como `ProdutoRepository`,
`ReservatorioRepository`, `MaquinaRepository` e `PedidoRepository`.

Os serviços utilizam os métodos disponibilizados por essas classes,
sem precisar concentrar toda a lógica de consulta ao banco.

### Benefícios

- Separação entre regras de negócio e acesso aos dados.
- Melhor organização e legibilidade do código.
- Consultas centralizadas.
- Facilidade para testar os serviços.
- Menor impacto caso a estratégia de persistência precise mudar.

### Custos

A utilização do padrão acrescenta arquivos e uma camada de indireção.
Em operações muito simples, essa separação pode parecer uma estrutura
adicional, mas contribui para a organização geral do projeto.

## 4. Padrão considerado e não aplicado — State

### Problema identificado

A máquina possui quatro estados principais: PRONTA, PREPARANDO,
MANUTENCAO e AGUARDANDO_LIMPEZA. As operações permitidas dependem
do estado atual.

### Justificativa para não aplicação

O padrão State foi considerado, mas não aplicado porque o projeto
possui poucas transições, concentradas em pontos específicos da lógica,
como a sincronização do preparo, a criação e o cancelamento de pedidos
e as operações de manutenção.

A implementação do State exigiria classes específicas para cada estado
e uma estrutura adicional de transição. Para o escopo atual, isso
aumentaria a complexidade sem trazer benefícios proporcionais.

Caso o sistema passe a ter mais estados ou comportamentos muito
diferentes para cada estado, a adoção desse padrão poderá ser reavaliada.

## 5. Decisão sobre o tempo de preparo

O sistema não utiliza um timer em execução para cada pedido.
Em vez disso, registra a previsão de término do preparo.

A função `sincronizar_preparo()` verifica se o horário atual já atingiu
a previsão de término e atualiza o status do pedido e da máquina.

O módulo `app/relogio.py` permite utilizar um relógio controlado nos
testes automatizados. Dessa forma, é possível avançar o tempo de teste
sem precisar aguardar o tempo real de preparo.

## 6. Diagrama da arquitetura

O diagrama de componentes está disponível no arquivo `diagrama.png`,
na pasta `docs/`.

Ele representa a comunicação entre a API, os serviços e os repositories,
além da organização das responsabilidades da aplicação.
