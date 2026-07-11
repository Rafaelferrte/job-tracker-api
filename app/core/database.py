from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.core.config import settings


# Todos os models vão herdar dessa classe base.
# É ela que o SQLAlchemy usa para saber "quais classes viram tabelas".
class Base(DeclarativeBase):
    pass


# O engine é a conexão de baixo nível com o banco.
# echo=settings.debug faz ele imprimir o SQL gerado no terminal — ótimo pra
# aprender o que o ORM está fazendo por baixo dos panos. Desligue em produção.
engine = create_async_engine(settings.database_url, echo=settings.debug)

# Fábrica de sessões. Cada requisição HTTP vai pegar sua própria sessão,
# usar, e fechar — nunca reaproveitamos sessão entre requisições.
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_db():
    """
    Dependency do FastAPI: injeta uma sessão de banco em cada endpoint
    que precisar, e garante que ela é fechada no final — mesmo se der erro.
    """
    async with AsyncSessionLocal() as session:
        yield session