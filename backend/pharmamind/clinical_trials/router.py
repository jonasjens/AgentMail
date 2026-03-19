"""Clinical trials API routes."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import case, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from pharmamind.auth.dependencies import get_current_user
from pharmamind.database import get_db
from pharmamind.models.trials import (
    AdverseEvent,
    ClinicalTrial,
    PatientCohort,
    TrialSite,
    TrialStatus,
)
from pharmamind.models.users import User
from pharmamind.schemas.trials import (
    AdverseEventCreate,
    AdverseEventResponse,
    PatientCohortResponse,
    TrialCreate,
    TrialDashboard,
    TrialResponse,
    TrialSiteResponse,
    TrialUpdate,
)

router = APIRouter(prefix="/clinical-trials", tags=["Clinical Trials"])


@router.post("/trials", response_model=TrialResponse, status_code=status.HTTP_201_CREATED)
async def create_trial(
    request: TrialCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    trial = ClinicalTrial(
        **request.model_dump(),
        organization_id=user.organization_id,
    )
    db.add(trial)
    await db.flush()
    return trial


@router.get("/trials", response_model=list[TrialResponse])
async def list_trials(
    phase: str | None = None,
    status_filter: str | None = None,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    query = select(ClinicalTrial).where(
        ClinicalTrial.organization_id == user.organization_id
    )
    if phase:
        query = query.where(ClinicalTrial.phase == phase)
    if status_filter:
        query = query.where(ClinicalTrial.status == status_filter)

    query = query.order_by(ClinicalTrial.created_at.desc())
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/trials/{trial_id}", response_model=TrialResponse)
async def get_trial(
    trial_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(ClinicalTrial).where(
            ClinicalTrial.id == trial_id,
            ClinicalTrial.organization_id == user.organization_id,
        )
    )
    trial = result.scalar_one_or_none()
    if not trial:
        raise HTTPException(status_code=404, detail="Trial not found")
    return trial


@router.patch("/trials/{trial_id}", response_model=TrialResponse)
async def update_trial(
    trial_id: uuid.UUID,
    request: TrialUpdate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(ClinicalTrial).where(
            ClinicalTrial.id == trial_id,
            ClinicalTrial.organization_id == user.organization_id,
        )
    )
    trial = result.scalar_one_or_none()
    if not trial:
        raise HTTPException(status_code=404, detail="Trial not found")

    for field, value in request.model_dump(exclude_unset=True).items():
        setattr(trial, field, value)

    await db.flush()
    return trial


# --- Sites ---


@router.get("/trials/{trial_id}/sites", response_model=list[TrialSiteResponse])
async def list_trial_sites(
    trial_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(TrialSite).where(TrialSite.trial_id == trial_id)
    )
    return result.scalars().all()


# --- Cohorts ---


@router.get("/trials/{trial_id}/cohorts", response_model=list[PatientCohortResponse])
async def list_cohorts(
    trial_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(PatientCohort).where(PatientCohort.trial_id == trial_id)
    )
    return result.scalars().all()


# --- Adverse Events ---


@router.post(
    "/trials/{trial_id}/adverse-events",
    response_model=AdverseEventResponse,
    status_code=status.HTTP_201_CREATED,
)
async def report_adverse_event(
    trial_id: uuid.UUID,
    request: AdverseEventCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # Verify trial exists
    trial_result = await db.execute(
        select(ClinicalTrial).where(
            ClinicalTrial.id == trial_id,
            ClinicalTrial.organization_id == user.organization_id,
        )
    )
    if not trial_result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Trial not found")

    ae = AdverseEvent(
        trial_id=trial_id,
        **request.model_dump(),
    )
    db.add(ae)
    await db.flush()
    return ae


@router.get("/trials/{trial_id}/adverse-events", response_model=list[AdverseEventResponse])
async def list_adverse_events(
    trial_id: uuid.UUID,
    severity: str | None = None,
    serious_only: bool = False,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    query = select(AdverseEvent).where(AdverseEvent.trial_id == trial_id)
    if severity:
        query = query.where(AdverseEvent.severity == severity)
    if serious_only:
        query = query.where(AdverseEvent.serious.is_(True))

    query = query.order_by(AdverseEvent.created_at.desc())
    result = await db.execute(query)
    return result.scalars().all()


# --- Dashboard ---


@router.get("/dashboard", response_model=TrialDashboard)
async def trial_dashboard(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Aggregate trial statistics for the organization."""
    base = select(ClinicalTrial).where(
        ClinicalTrial.organization_id == user.organization_id
    )

    # Total trials
    total = (await db.execute(select(func.count()).select_from(base.subquery()))).scalar()

    # By phase
    phase_result = await db.execute(
        select(ClinicalTrial.phase, func.count())
        .where(ClinicalTrial.organization_id == user.organization_id)
        .group_by(ClinicalTrial.phase)
    )
    by_phase = {str(row[0].value): row[1] for row in phase_result.all()}

    # By status
    status_result = await db.execute(
        select(ClinicalTrial.status, func.count())
        .where(ClinicalTrial.organization_id == user.organization_id)
        .group_by(ClinicalTrial.status)
    )
    by_status = {str(row[0].value): row[1] for row in status_result.all()}

    # Total enrollment
    enrollment = (
        await db.execute(
            select(func.coalesce(func.sum(ClinicalTrial.current_enrollment), 0)).where(
                ClinicalTrial.organization_id == user.organization_id
            )
        )
    ).scalar()

    # AE summary
    ae_result = await db.execute(
        select(AdverseEvent.severity, func.count())
        .join(ClinicalTrial)
        .where(ClinicalTrial.organization_id == user.organization_id)
        .group_by(AdverseEvent.severity)
    )
    ae_summary = {str(row[0].value): row[1] for row in ae_result.all()}

    return TrialDashboard(
        total_trials=total,
        by_phase=by_phase,
        by_status=by_status,
        total_enrollment=enrollment,
        adverse_events_summary=ae_summary,
    )
