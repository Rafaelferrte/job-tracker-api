import uuid
from datetime import date, datetime
from pydantic import BaseModel, ConfigDict, HttpUrl

from app.models.application import ApplicationStatus


class ApplicationCreate(BaseModel):
    """O que a API espera ao criar uma candidatura."""
    company_name: str
    role_title: str
    job_url: str | None = None
    notes: str | None = None
    applied_at: date


class ApplicationUpdate(BaseModel):
    """
    Todos os campos são opcionais aqui — permite atualização parcial
    (o cliente manda só o que quer mudar, ex: só o status).
    """
    company_name: str | None = None
    role_title: str | None = None
    job_url: str | None = None
    notes: str | None = None
    status: ApplicationStatus | None = None
    applied_at: date | None = None


class ApplicationOut(BaseModel):
    id: uuid.UUID
    company_name: str
    role_title: str
    job_url: str | None
    notes: str | None
    status: ApplicationStatus
    applied_at: date
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)