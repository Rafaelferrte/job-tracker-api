# Job Tracker API

API REST para gerenciar candidaturas de vagas de emprego/estágio — criada como projeto de portfólio para demonstrar habilidades em desenvolvimento backend com Python.

## Funcionalidades

- Autenticação de usuários com JWT (registro e login)
- CRUD completo de candidaturas (criar, listar, buscar, atualizar, deletar)
- Filtros combináveis: por status, empresa (busca parcial), intervalo de datas
- Rastreamento automático de histórico de mudanças de status
- Dashboard de estatísticas: contagem por status, taxa de conversão, tempo médio até primeira resposta
- Documentação interativa automática (Swagger/OpenAPI)

## Stack técnica

| Camada | Tecnologia |
|---|---|
| Framework web | FastAPI |
| Banco de dados | PostgreSQL |
| ORM | SQLAlchemy 2.0 (async) |
| Migrations | Alembic |
| Autenticação | JWT (python-jose) + bcrypt |
| Containerização | Docker + Docker Compose |
| Validação de dados | Pydantic v2 |

## Por que essas escolhas técnicas

- **SQLAlchemy assíncrono**: permite que a API atenda múltiplas requisições concorrentes sem bloquear enquanto espera o banco responder.
- **UUID como chave primária**: evita IDs sequenciais adivinháveis (`/applications/1`, `/applications/2`), reduzindo superfície de ataque.
- **Tabela de histórico separada** (`status_history`): guardar apenas o status atual da candidatura perderia a informação de *quando* cada mudança aconteceu — essencial para calcular métricas como tempo médio de resposta.
- **Alembic**: qualquer mudança no schema do banco é versionada e reproduzível, em vez de alterações manuais no banco.

## Como rodar localmente

### Pré-requisitos
- Python 3.12+
- Docker Desktop

### Passos

1. Clone o repositório e entre na pasta:
```bash
   git clone https://github.com/Rafaelferrte/job-tracker-api.git
   cd job-tracker-api
```

2. Crie e ative o ambiente virtual:
```bash
   python -m venv venv
   venv\Scripts\Activate.ps1   # Windows
   source venv/bin/activate     # Linux/Mac
```

3. Instale as dependências:
```bash
   pip install -r requirements.txt
```

4. Copie o `.env.example` para `.env` e ajuste os valores (especialmente `SECRET_KEY`):
```bash
   cp .env.example .env
```

5. Suba o banco de dados:
```bash
   docker compose up -d
```

6. Aplique as migrations:
```bash
   alembic upgrade head
```

7. Rode a aplicação:
```bash
   uvicorn app.main:app --reload
```

8. Acesse a documentação interativa em `http://localhost:8000/docs`

## Endpoints principais

| Método | Rota | Descrição |
|---|---|---|
| POST | `/auth/register` | Cria um novo usuário |
| POST | `/auth/login` | Autentica e retorna um token JWT |
| POST | `/applications/` | Cria uma candidatura |
| GET | `/applications/` | Lista candidaturas (com filtros opcionais) |
| GET | `/applications/{id}` | Busca uma candidatura específica |
| PATCH | `/applications/{id}` | Atualiza parcialmente uma candidatura |
| DELETE | `/applications/{id}` | Remove uma candidatura |
| GET | `/applications/stats/summary` | Estatísticas agregadas das candidaturas |

## Roadmap

- [x] Autenticação JWT
- [x] CRUD de candidaturas com filtros
- [x] Histórico de status e estatísticas
- [x] Testes automatizados
- [x] Containerização completa (API + banco)
- [x] Deploy em produção

## Demo ao vivo

🔗 [https://job-tracker-api-o3eg.onrender.com/docs](https://job-tracker-api-o3eg.onrender.com/docs)

> Nota: hospedado no free tier do Render — a primeira requisição após um período de inatividade pode levar ~30-60s para responder (cold start).

## Autor

Rafael — estudante de Desenvolvimento de Software Multiplataforma (Fatec) e Técnico em Desenvolvimento de Sistemas (ETEC).

## Link

https://github.com/Rafaelferrte/job-tracker-api.git
