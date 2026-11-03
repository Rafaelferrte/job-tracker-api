# Job Tracker API

API REST para organizar e acompanhar candidaturas a vagas de emprego e estágio. O projeto foi desenvolvido como aplicação de portfólio para praticar desenvolvimento backend, autenticação, persistência de dados, testes e containerização.

**Tecnologias:** Python · FastAPI · PostgreSQL · SQLAlchemy 2 · Alembic · Pydantic · JWT · Docker

- **Demonstração / Swagger:** https://job-tracker-api-o3eg.onrender.com/docs
- **Repositório:** https://github.com/Rafaelferrte/job-tracker-api

## Funcionalidades

- Cadastro e autenticação de usuários com JWT.
- Senhas protegidas com hash bcrypt.
- CRUD de candidaturas.
- Filtros combináveis por status, empresa (busca parcial) e intervalo de datas.
- Histórico de alterações de status das candidaturas.
- Dashboard com estatísticas, incluindo contagem por status, taxa de conversão e tempo médio até a primeira resposta.
- Documentação interativa da API com Swagger / OpenAPI.

## Visão geral da arquitetura

A aplicação separa as responsabilidades entre rotas HTTP, schemas de validação, modelos de persistência e componentes centrais de configuração, banco de dados e segurança.

```mermaid
flowchart TD
    Client[Cliente HTTP / Swagger] --> API[FastAPI]
    API --> Auth[Rotas de autenticação]
    API --> Apps[Rotas de candidaturas]
    Auth --> Security[Segurança / JWT]
    Auth --> Schemas[Schemas Pydantic]
    Apps --> Schemas
    Apps --> Models[Modelos SQLAlchemy]
    Models --> DB[(PostgreSQL)]
    DB <--> Migrations[Alembic]
```

## Organização do código

```text
app/
├── core/       # Configuração, banco, dependências e segurança
├── models/     # Modelos SQLAlchemy
├── routers/    # Endpoints de autenticação e candidaturas
├── schemas/    # Validação e serialização com Pydantic
├── services/  # Camada de serviços
└── main.py     # Inicialização da aplicação
alembic/        # Migrações do banco de dados
tests/          # Testes automatizados
```

## Tecnologias e decisões técnicas

| Camada | Tecnologia | Utilização |
|---|---|---|
| API | FastAPI | Construção dos endpoints REST |
| Linguagem | Python | Implementação da aplicação |
| Banco de dados | PostgreSQL | Persistência dos dados |
| ORM | SQLAlchemy 2.0 assíncrono | Mapeamento e operações com o banco |
| Migrações | Alembic | Versionamento do schema |
| Validação | Pydantic v2 | Validação e serialização de dados |
| Autenticação | JWT, python-jose e bcrypt | Tokens e proteção de senhas |
| Infraestrutura | Docker Compose | Execução dos serviços |
| Testes | Pytest, pytest-asyncio e HTTPX | Testes automatizados |

### Algumas decisões de projeto

- **Operações assíncronas com SQLAlchemy:** permitem que a aplicação utilize I/O assíncrono nas operações com o banco.
- **UUID como identificador:** evita expor identificadores sequenciais simples nos recursos da API.
- **Histórico de status separado:** preserva quando cada candidatura mudou de etapa, permitindo calcular métricas ao longo do tempo.
- **Alembic:** mantém as alterações do schema versionadas e reproduzíveis.

## Principais endpoints

| Método | Rota | Descrição |
|---|---|---|
| POST | `/auth/register` | Cadastro de usuário |
| POST | `/auth/login` | Autenticação e emissão de token |
| POST | `/applications/` | Criação de candidatura |
| GET | `/applications/` | Listagem com filtros opcionais |
| GET | `/applications/{id}` | Consulta de candidatura |
| PATCH | `/applications/{id}` | Atualização parcial |
| DELETE | `/applications/{id}` | Exclusão de candidatura |
| GET | `/applications/stats/summary` | Estatísticas agregadas |

A especificação completa fica disponível no Swagger quando a aplicação está em execução, em `/docs`.

## Como executar localmente

### Pré-requisitos

- Python 3.12 ou superior.
- Docker Engine e Docker Compose (ou Docker Desktop).
- Git.

### 1. Clone o repositório

```bash
git clone https://github.com/Rafaelferrte/job-tracker-api.git
cd job-tracker-api
```

### 2. Crie e ative um ambiente virtual

**Linux / macOS**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows (PowerShell)**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Instale as dependências

```bash
pip install -r requirements.txt
```

### 4. Configure as variáveis de ambiente

Copie o arquivo de exemplo e ajuste os valores para seu ambiente:

**Linux / macOS**
```bash
cp .env.example .env
```

**Windows (PowerShell)**
```powershell
Copy-Item .env.example .env
```

Configure especialmente a chave secreta e os parâmetros de conexão com o banco. Não compartilhe seu arquivo `.env` nem credenciais reais.

### 5. Inicie o banco de dados

```bash
docker compose up -d
```

### 6. Execute as migrações

```bash
alembic upgrade head
```

### 7. Inicie a API

```bash
uvicorn app.main:app --reload
```

A API ficará disponível em `http://localhost:8000` e a documentação interativa em `http://localhost:8000/docs`.

## Testes

Com as dependências instaladas e as variáveis de ambiente configuradas para o ambiente de testes, execute:

```bash
pytest
```

## Demonstração online

A documentação da API está publicada no Render:

**[Acessar Job Tracker API — Swagger](https://job-tracker-api-o3eg.onrender.com/docs)**

> A aplicação utiliza o plano gratuito do Render. Após um período sem acessos, a primeira requisição pode demorar devido ao processo de inicialização (*cold start*).

## Autor

**Rafael Ferrete**  
Estudante de Desenvolvimento de Software Multiplataforma na Fatec.

[GitHub](https://github.com/Rafaelferrte)
