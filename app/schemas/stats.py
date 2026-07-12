from pydantic import BaseModel

from app.models.application import ApplicationStatus


class StatusCount(BaseModel):
    status: ApplicationStatus
    count: int


class StatsSummary(BaseModel):
    total_applications: int
    by_status: list[StatusCount]
    conversion_rate_to_interview: float  # % de candidaturas que chegaram a pelo menos "interview"
    avg_days_to_first_response: float | None  # None se não houver dados suficientes ainda