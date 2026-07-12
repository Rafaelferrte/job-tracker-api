import uuid
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, Date

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.models.application import Application, StatusHistory, ApplicationStatus
from app.schemas.application import ApplicationCreate, ApplicationUpdate, ApplicationOut
from app.schemas.stats import StatsSummary, StatusCount

router = APIRouter(prefix="/applications", tags=["applications"])


@router.post("/", response_model=ApplicationOut, status_code=status.HTTP_201_CREATED)
async def create_application(
    payload: ApplicationCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    application = Application(
        user_id=current_user.id,
        company_name=payload.company_name,
        role_title=payload.role_title,
        job_url=payload.job_url,
        notes=payload.notes,
        applied_at=payload.applied_at,
        status=ApplicationStatus.APPLIED,  # toda candidatura nasce como "applied"
    )
    db.add(application)
    await db.flush()  # garante que application.id já existe, sem fechar a transação ainda

    # Registra o primeiro evento no histórico
    db.add(StatusHistory(application_id=application.id, status=ApplicationStatus.APPLIED))

    await db.commit()
    await db.refresh(application)
    return application

@router.get("/stats/summary", response_model=StatsSummary)
async def get_stats_summary(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # 1. Contagem de candidaturas agrupadas por status
    status_result = await db.execute(
        select(Application.status, func.count(Application.id))
        .where(Application.user_id == current_user.id)
        .group_by(Application.status)
    )
    by_status = [StatusCount(status=row[0], count=row[1]) for row in status_result.all()]
    total = sum(item.count for item in by_status)

    # 2. Taxa de conversão: % de candidaturas que chegaram a entrevista ou além
    interview_stage_statuses = [
        ApplicationStatus.INTERVIEW,
        ApplicationStatus.TECHNICAL_TEST,
        ApplicationStatus.OFFER,
    ]
    reached_result = await db.execute(
        select(func.count(func.distinct(StatusHistory.application_id)))
        .join(Application, Application.id == StatusHistory.application_id)
        .where(
            Application.user_id == current_user.id,
            StatusHistory.status.in_(interview_stage_statuses),
        )
    )
    reached_count = reached_result.scalar_one()
    conversion_rate = round((reached_count / total * 100), 1) if total > 0 else 0.0

    # 3. Tempo médio (em dias) até a primeira mudança de status
    #    row_number() numera os eventos de cada candidatura em ordem cronológica.
    #    O evento de rn=1 é sempre o "applied" inicial; rn=2 é a primeira mudança real.
    rn = (
        func.row_number()
        .over(partition_by=StatusHistory.application_id, order_by=StatusHistory.changed_at)
        .label("rn")
    )
    ranked = select(StatusHistory.application_id, StatusHistory.changed_at, rn).subquery()

    second_entry = (
        select(ranked.c.application_id, ranked.c.changed_at)
        .where(ranked.c.rn == 2)
        .subquery()
    )

    avg_days_result = await db.execute(
        select(func.avg(func.cast(second_entry.c.changed_at, Date) - Application.applied_at))
        .select_from(second_entry)
        .join(Application, Application.id == second_entry.c.application_id)
        .where(Application.user_id == current_user.id)
    )
    avg_days_raw = avg_days_result.scalar_one_or_none()
    avg_days = round(float(avg_days_raw), 1) if avg_days_raw is not None else None

    return StatsSummary(
        total_applications=total,
        by_status=by_status,
        conversion_rate_to_interview=conversion_rate,
        avg_days_to_first_response=avg_days,
    )

@router.get("/", response_model=list[ApplicationOut])
async def list_applications(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    status_filter: ApplicationStatus | None = Query(None, alias="status"),
    company_name: str | None = Query(None),
    applied_after: date | None = Query(None),
    applied_before: date | None = Query(None),
):
    query = select(Application).where(Application.user_id == current_user.id)

    # Cada filtro só entra na query se o cliente realmente mandou o parâmetro
    if status_filter is not None:
        query = query.where(Application.status == status_filter)

    if company_name is not None:
        # ilike = case-insensitive LIKE. "%valor%" = busca parcial, não precisa ser exato
        query = query.where(Application.company_name.ilike(f"%{company_name}%"))

    if applied_after is not None:
        query = query.where(Application.applied_at >= applied_after)

    if applied_before is not None:
        query = query.where(Application.applied_at <= applied_before)

    query = query.order_by(Application.applied_at.desc())

    result = await db.execute(query)
    return result.scalars().all()

async def _get_application_or_404(
    application_id: uuid.UUID, db: AsyncSession, current_user: User
) -> Application:
    result = await db.execute(
        select(Application).where(
            Application.id == application_id,
            Application.user_id == current_user.id,
        )
    )
    application = result.scalar_one_or_none()
    if application is None:
        raise HTTPException(status_code=404, detail="Candidatura não encontrada")
    return application


@router.get("/{application_id}", response_model=ApplicationOut)
async def get_application(
    application_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await _get_application_or_404(application_id, db, current_user)


@router.patch("/{application_id}", response_model=ApplicationOut)
async def update_application(
    application_id: uuid.UUID,
    payload: ApplicationUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    application = await _get_application_or_404(application_id, db, current_user)

    # model_dump(exclude_unset=True) pega só os campos que o cliente
    # realmente enviou no JSON — não os que ficaram com valor default None.
    # Isso é o que torna o update "parcial" de verdade.
    update_data = payload.model_dump(exclude_unset=True)

    new_status = update_data.get("status")
    status_changed = new_status is not None and new_status != application.status

    for field, value in update_data.items():
        setattr(application, field, value)

    if status_changed:
        db.add(StatusHistory(application_id=application.id, status=new_status))

    await db.commit()
    await db.refresh(application)
    return application

@router.delete("/{application_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_application(
    application_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    application = await _get_application_or_404(application_id, db, current_user)
    await db.delete(application)
    await db.commit()