# ☕ API Máquina de Café

Projeto desenvolvido para a disciplina de Engenharia de Software de Informação
(ESI). A aplicação representa o funcionamento de uma máquina de café automática
por meio de uma API REST.

A API permite que clientes consultem as bebidas, insiram crédito, façam
pedidos e solicitem troco. Também oferece funcionalidades para que um operador
autenticado consulte e reabasteça o estoque, altere preços, controle a manutenção
e consulte relatórios de vendas.

O projeto não possui interface gráfica ou hardware: as operações podem ser
executadas pelo Swagger, Postman ou outra ferramenta que faça requisições HTTP.

## Tecnologias utilizadas

- **Python 3.11 ou superior**
- **FastAPI** — criação da API REST;
- **SQLite** — persistência dos dados;
- **SQLAlchemy** — acesso ao banco de dados;
- **Pydantic** — validação dos dados recebidos pela API;
- **pytest e pytest-cov** — testes automatizados e cobertura;
- **Pylint** — análise estática do código;
- **Radon** — análise de complexidade e manutenibilidade;
- **Postman** — coleção de requisições para demonstração.

## Funcionalidades

### Cliente

- Consultar o cardápio e a disponibilidade das bebidas;
- Consultar o estado e o crédito atual da máquina;
- Inserir crédito;
- Solicitar a devolução do crédito restante;
- Criar e consultar pedidos;
- Cancelar um pedido enquanto ele estiver em preparo.

### Operador

- Fazer login e obter um token de acesso;
- Consultar os níveis dos reservatórios;
- Reabastecer os ingredientes e copos;
- Alterar o preço de uma bebida;
- Entrar e sair do modo de manutenção;
- Registrar a limpeza da máquina;
- Consultar relatórios de vendas por período.

## Cardápio

| ID | Bebida | Preço inicial | Tempo de preparo |
|---:|---|---:|---:|
| 1 | Café expresso | R$ 4,00 | 5 segundos |
| 2 | Café longo | R$ 4,50 | 8 segundos |
| 3 | Café com leite | R$ 6,00 | 10 segundos |
| 4 | Cappuccino | R$ 6,50 | 12 segundos |
| 5 | Chocolate quente | R$ 7,00 | 12 segundos |

O cliente pode escolher de **0 a 3 porções de açúcar**, com 5 g por
porção e sem custo adicional. Cada bebida também utiliza um copo.

Os preços apresentados são os valores iniciais e podem ser alterados
pelo operador.

## Estados da máquina

| Estado | Descrição |
|---|---|
| `PRONTA` | A máquina está disponível para receber crédito e pedidos. |
| `PREPARANDO` | Uma bebida está em preparo. Novos pedidos são bloqueados. |
| `AGUARDANDO_LIMPEZA` | A máquina atingiu 30 preparos desde a última limpeza e aguarda a limpeza pelo operador. |
| `MANUTENCAO` | A máquina foi colocada em manutenção pelo operador. |

## Estrutura do projeto

```text
maquina-cafe/
├── app/
│   ├── api/                 # Rotas, validações e autenticação HTTP
│   ├── repositories/        # Acesso aos dados
│   ├── services/            # Regras de negócio
│   ├── config.py            # Configurações da aplicação
│   ├── database.py          # Conexão com o banco de dados
│   ├── dominio.py           # Estados e funções do domínio
│   ├── erros.py             # Erros e respostas padronizadas
│   ├── main.py              # Inicialização da API
│   ├── models.py            # Modelos das tabelas
│   ├── relogio.py           # Relógio usado pela aplicação
│   └── seed.py              # Dados iniciais
├── docs/
│   ├── projeto.md           # Documento de projeto e diagrama
│   ├── qualidade.md         # Relatório de qualidade
│   ├── contribuicoes.md     # Contribuições individuais
│   └── maquina-cafe.postman_collection.json
├── tests/
│   ├── integration/         # Testes de integração da API
│   ├── unit/                # Testes unitários dos serviços
│   └── conftest.py          # Configurações compartilhadas dos testes
├── .env.example             # Exemplo de configuração
├── pytest.ini               # Configuração do pytest
├── requirements.txt         # Dependências do projeto
└── README.md
```

> Os arquivos de documentação são adicionados conforme a conclusão das
> etapas do projeto.

## Como executar o projeto

### 1. Pré-requisitos

É necessário ter instalado:

- Python 3.11 ou superior;
- Git, para clonar o repositório;
- Postman, caso deseje utilizar a coleção de requisições.

Para conferir a instalação do Python:

```powershell
python --version
```

Para conferir o Git:

```powershell
git --version
```

### 2. Clonar o repositório

```powershell
git clone [LINK-DO-REPOSITORIO]
```

Entre na pasta criada:

```powershell
cd maquina-cafe
```

Substitua `[LINK-DO-REPOSITORIO]` pelo endereço do repositório no GitHub.

### 3. Instalar as dependências

Na pasta principal do projeto, execute:

```powershell
python -m pip install -r requirements.txt
```

Se o Python informar que o módulo `pip` não foi encontrado, tente:

```powershell
python -m ensurepip --upgrade
```

Depois, execute novamente o comando de instalação das dependências.

### 4. Configurar as variáveis de ambiente

Crie o arquivo `.env` a partir do arquivo de exemplo:

```powershell
Copy-Item .env.example .env
```

O arquivo de exemplo contém configurações semelhantes a:

```env
DATABASE_URL=sqlite:///./maquina.db
OPERADOR_USUARIO=admin
OPERADOR_SENHA=admin123
```

As credenciais acima são valores de exemplo para execução local. Elas
podem ser alteradas no arquivo `.env`.

O arquivo `.env` não deve ser enviado ao repositório, pois pode conter
credenciais locais.

### 5. Iniciar a API

Execute:

```powershell
python -m uvicorn app.main:app --reload
```

Com a aplicação em execução, acesse:

- **Swagger:** http://127.0.0.1:8000/docs
- **OpenAPI:** http://127.0.0.1:8000/openapi.json

Para encerrar o servidor, pressione:

```text
Ctrl + C
```

Na primeira inicialização, o banco de dados e os dados iniciais são
criados. O estoque começa cheio e o cardápio recebe os preços iniciais.

## Como executar os testes

Na pasta principal do projeto, execute:

```powershell
python -m pytest -q
```

Para executar os testes e apresentar a cobertura no terminal:

```powershell
python -m pytest --cov=app --cov-report=term-missing
```

Para gerar também um relatório HTML:

```powershell
python -m pytest --cov=app --cov-report=term-missing --cov-report=html
```

O relatório HTML é criado em:

```text
htmlcov/index.html
```

Para executar apenas o teste de integração do fluxo completo:

```powershell
python -m pytest tests/integration/test_fluxo_completo.py -q
```

## Análise estática

Para executar o Pylint:

```powershell
python -m pylint app --disable=too-few-public-methods
```

Para analisar a complexidade ciclomática:

```powershell
python -m radon cc app -a -s
```

Para analisar o índice de manutenibilidade:

```powershell
python -m radon mi app -s
```

Os resultados obtidos e suas limitações estão descritos em
[`docs/qualidade.md`](docs/qualidade.md).

## Endpoints da API

### Cliente

| Método | Rota | Descrição |
|---|---|---|
| `GET` | `/produtos` | Lista as bebidas e sua disponibilidade. |
| `GET` | `/status` | Consulta o estado e o crédito da máquina. |
| `POST` | `/credito` | Insere crédito na máquina. |
| `POST` | `/troco` | Devolve o crédito restante. |
| `POST` | `/pedidos` | Cria um pedido de bebida. |
| `GET` | `/pedidos/{id}` | Consulta um pedido. |
| `POST` | `/pedidos/{id}/cancelar` | Cancela um pedido em preparo. |

### Operador

Exceto pelo login, as rotas de operador exigem autenticação por token.

| Método | Rota | Descrição |
|---|---|---|
| `POST` | `/operador/login` | Autentica o operador e retorna um token. |
| `GET` | `/operador/estoque` | Consulta os níveis dos reservatórios. |
| `POST` | `/operador/estoque/reabastecer` | Adiciona itens ao estoque. |
| `PUT` | `/operador/produtos/{id}/preco` | Altera o preço de uma bebida. |
| `POST` | `/operador/manutencao` | Entra ou sai do modo de manutenção. |
| `POST` | `/operador/limpeza` | Registra a limpeza da máquina. |
| `GET` | `/operador/relatorio` | Consulta as vendas de um período. |

A documentação interativa com os formatos das requisições e respostas
está disponível em `/docs` enquanto a aplicação estiver em execução.

## Exemplo de utilização

Os exemplos abaixo usam os preços e as credenciais iniciais do projeto.
Os resultados podem mudar caso o banco já contenha alterações anteriores.

### 1. Consultar o cardápio

```http
GET /produtos
```

### 2. Inserir crédito

```http
POST /credito
```

Corpo da requisição:

```json
{
  "valor": 10.0
}
```

A máquina passa a ter R$ 10,00 de crédito, considerando que o crédito
inicial era zero.

### 3. Solicitar um cappuccino

```http
POST /pedidos
```

Corpo da requisição:

```json
{
  "produto_id": 4,
  "acucar": 2
}
```

Nesse exemplo:

- `produto_id: 4` identifica o cappuccino;
- `acucar: 2` solicita duas porções de açúcar.

Com o preço inicial de R$ 6,50 e crédito inicial de R$ 10,00, o crédito
restante será de R$ 3,50. Esse valor pode ser consultado em:

```http
GET /status
```

O pedido começa com o estado `EM_PREPARO`. Após o tempo previsto, uma
consulta permite verificar sua conclusão.

> Na implementação atual, o campo de entrada do identificador é
> `produto_id`. A resposta do pedido apresenta o campo `produtoId`.

### 4. Solicitar o troco

```http
POST /troco
```

A operação devolve o crédito disponível e zera o saldo.

## Autenticação do operador

### 1. Fazer login

```http
POST /operador/login
```

Exemplo de corpo:

```json
{
  "usuario": "admin",
  "senha": "admin123"
}
```

A resposta contém um token:

```json
{
  "token": "TOKEN_GERADO",
  "tipo": "Bearer"
}
```

### 2. Usar o token

Nas demais rotas do operador, envie o cabeçalho:

```http
Authorization: Bearer TOKEN_GERADO
```

No Swagger, clique em **Authorize**, informe o token e confirme a
autorização. Depois, execute as rotas desejadas.

## Exemplo de operação do estoque

### Consultar os reservatórios

```http
GET /operador/estoque
```

### Entrar em manutenção

```http
POST /operador/manutencao
```

Corpo:

```json
{
  "acao": "entrar"
}
```

### Reabastecer água

```http
POST /operador/estoque/reabastecer
```

Corpo:

```json
{
  "item": "agua",
  "quantidade": 40
}
```

A quantidade enviada é **adicionada** ao estoque atual. A operação só é
permitida em manutenção e não pode ultrapassar a capacidade do
reservatório.

Como o estoque começa cheio, é necessário que exista espaço no
reservatório antes de reabastecê-lo.

### Registrar limpeza

```http
POST /operador/limpeza
```

A limpeza é permitida em modo de manutenção e zera o contador de
preparos desde a última limpeza.

### Sair da manutenção

```http
POST /operador/manutencao
```

Corpo:

```json
{
  "acao": "sair"
}
```

Se a limpeza obrigatória ainda estiver pendente, a máquina volta ao
estado `AGUARDANDO_LIMPEZA`. Caso contrário, volta a `PRONTA`.

## Relatório de vendas

O operador pode consultar o relatório informando as datas inicial e
final:

```http
GET /operador/relatorio?inicio=2026-12-01&fim=2026-12-12
```

As datas usam o formato `AAAA-MM-DD`. O período inclui os dias inicial e
final.

O relatório apresenta:

- Quantidade total de pedidos considerados;
- Faturamento total;
- Quantidade e faturamento por bebida.

Pedidos cancelados não são contabilizados.

## Coleção Postman

A coleção está disponível em:

[`docs/maquina-cafe.postman_collection.json`](docs/maquina-cafe.postman_collection.json)

Para utilizá-la:

1. Abra o Postman.
2. Clique em **Import**.
3. Selecione o arquivo da coleção.
4. Inicie a API localmente.
5. Execute as requisições na ordem desejada.
6. Faça o login antes de executar as rotas protegidas do operador.

A coleção utiliza a variável `baseUrl`, configurada inicialmente como:

```text
http://127.0.0.1:8000
```

Após o login bem-sucedido, o token é salvo na variável da coleção para
uso nas requisições do operador.

> Confira o corpo das requisições da coleção com a documentação em
> `/docs`. Em particular, a implementação atual recebe `produto_id`
> para criar pedidos.

## Decisões técnicas

- **Persistência:** os dados são armazenados em SQLite por meio do
  SQLAlchemy, permitindo que informações como estoque, estado da
  máquina, crédito e pedidos sejam mantidas após reiniciar a aplicação.
- **Valores monetários:** os valores são armazenados em centavos
  inteiros e apresentados em reais pela API.
- **Tempo de preparo:** a aplicação registra uma previsão de término e
  atualiza o estado do pedido por meio da sincronização do preparo.
- **Autenticação:** o operador recebe um token que deve ser enviado nas
  rotas protegidas.
- **Separação de responsabilidades:** as rotas tratam das requisições
  HTTP, os serviços concentram as regras de negócio e os repositórios
  realizam o acesso aos dados.
- **Padrão Repository:** foi utilizado para separar o acesso ao banco
  das regras de negócio.
- **Relatório:** pedidos cancelados não são contabilizados. Conforme a
  decisão adotada pela dupla, pedidos concluídos e em preparo entram no
  relatório.
- **Preços:** o preço deve ser positivo e não pode conter frações de
  centavo.
- **Estoque inicial:** na primeira inicialização, os reservatórios são
  criados com suas capacidades completas.

Mais detalhes sobre a arquitetura e as decisões de projeto estão em
[`docs/projeto.md`](docs/projeto.md).

## Documentação do projeto

- [Documento de projeto e diagrama](docs/projeto.md)
- [Relatório de qualidade](docs/qualidade.md)
- [Contribuições individuais](docs/contribuicoes.md)
- [Coleção Postman](docs/maquina-cafe.postman_collection.json)

## Vídeo de apresentação

**Link:** [preencher com o link do vídeo]

## Integrantes

- **[Carolina Assunção Fonseca - NUSP 15635757]**
- **[Maria Luiza Silva de Sousa - NUSP 15648803]**

## Disciplina

Projeto desenvolvido para a disciplina de Engenharia de Software de
Informação — ESI.