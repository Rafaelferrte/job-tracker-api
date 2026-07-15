import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

from app.main import app
from app.core.database import Base, get_db

TEST_DATABASE_URL = "postgresql+asyncpg://jobtracker_test:jobtracker_test@localhost:5433/jobtracker_test"


@pytest_asyncio.fixture(scope="function")
async def db_session():
    """
    Cria um engine NOVO a cada teste (vinculado ao event loop desse teste
    específico), cria as tabelas, entrega a sessão, e desmonta tudo no final.
    Criar o engine aqui dentro (em vez de no nível do módulo) evita o erro
    clássico de "Event loop is closed" em testes async no Windows.
    """
    engine = create_async_engine(TEST_DATABASE_URL)
    session_local = async_sessionmaker(bind=engine, expire_on_commit=False)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with session_local() as session:
        yield session

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

    await engine.dispose()


@pytest_asyncio.fixture(scope="function")
async def client(db_session):
    """
    Cliente HTTP de testes. Toda vez que um endpoint pedir uma sessão de
    banco via Depends(get_db), ele recebe a sessão de TESTE, não a de
    desenvolvimento.
    """
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()

@pytest_asyncio.fixture(scope="function")
async def auth_client(client: AsyncClient):
    """
    Cliente já autenticado: registra um usuário, faz login, e configura
    o header Authorization automaticamente para todas as requisições
    feitas com esse cliente.
    """
    await client.post(
        "/auth/register",
        json={"email": "fixture@exemplo.com", "password": "senha123", "full_name": "Usuário Fixture"},
    )
    login_response = await client.post(
        "/auth/login",
        json={"email": "fixture@exemplo.com", "password": "senha123"},
    )
    token = login_response.json()["access_token"]
    client.headers["Authorization"] = f"Bearer {token}"
    return client