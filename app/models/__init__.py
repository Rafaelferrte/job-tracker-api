# Importar todos os models aqui garante que o SQLAlchemy "enxerga" todas
# as tabelas quando o Alembic for usado — mesmo que ninguém importe
# application.py diretamente em outro lugar.
from app.models.user import User
from app.models.application import Application, StatusHistory, ApplicationStatus

__all__ = ["User", "Application", "StatusHistory", "ApplicationStatus"]