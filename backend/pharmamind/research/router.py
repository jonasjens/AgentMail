"""R&D pipeline API routes."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from pharmamind.auth.dependencies import get_current_user
from pharmamind.database import get_db
from pharmamind.models.projects import (
    Experiment,
    ExperimentResult,
    ExperimentStatus,
    ResearchProject,
)
from pharmamind.models.users import User
from pharmamind.schemas.projects import (
    ExperimentCreate,
    ExperimentResponse,
    ExperimentResultCreate,
    ExperimentResultResponse,
    PipelineDashboard,
    ProjectCreate,
    ProjectResponse,
    ProjectUpdate,
)

router = APIRouter(prefix="/research", tags=["R&D Pipeline"])


# --- Projects ---


@router.post("/projects", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
async def create_project(
    request: ProjectCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    project = ResearchProject(
        **request.model_dump(),
        lead_scientist_id=user.id,
        organization_id=user.organization_id,
    )
    db.add(project)
    await db.flush()
    return project


@router.get("/projects", response_model=list[ProjectResponse])
async def list_projects(
    stage: str | None = None,
    status_filter: str | None = None,
    therapeutic_area: str | None = None,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    query = select(ResearchProject).where(
        ResearchProject.organization_id == user.organization_id
    )
    if stage:
        query = query.where(ResearchProject.stage == stage)
    if status_filter:
        query = query.where(ResearchProject.status == status_filter)
    if therapeutic_area:
        query = query.where(ResearchProject.therapeutic_area.ilike(f"%{therapeutic_area}%"))

    query = query.order_by(ResearchProject.created_at.desc())
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/projects/{project_id}", response_model=ProjectResponse)
async def get_project(
    project_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(ResearchProject).where(
            ResearchProject.id == project_id,
            ResearchProject.organization_id == user.organization_id,
        )
    )
    project = result.scalar_one_or_none()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


@router.patch("/projects/{project_id}", response_model=ProjectResponse)
async def update_project(
    project_id: uuid.UUID,
    request: ProjectUpdate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(ResearchProject).where(
            ResearchProject.id == project_id,
            ResearchProject.organization_id == user.organization_id,
        )
    )
    project = result.scalar_one_or_none()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    for field, value in request.model_dump(exclude_unset=True).items():
        setattr(project, field, value)

    await db.flush()
    return project


# --- Experiments ---


@router.post(
    "/projects/{project_id}/experiments",
    response_model=ExperimentResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_experiment(
    project_id: uuid.UUID,
    request: ExperimentCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # Verify project
    proj = await db.execute(
        select(ResearchProject).where(
            ResearchProject.id == project_id,
            ResearchProject.organization_id == user.organization_id,
        )
    )
    if not proj.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Project not found")

    experiment = Experiment(
        project_id=project_id,
        scientist_id=user.id,
        **request.model_dump(),
    )
    db.add(experiment)
    await db.flush()
    await db.refresh(experiment, ["results"])
    return experiment


@router.get("/projects/{project_id}/experiments", response_model=list[ExperimentResponse])
async def list_experiments(
    project_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Experiment)
        .where(Experiment.project_id == project_id)
        .options(selectinload(Experiment.results))
        .order_by(Experiment.created_at.desc())
    )
    return result.scalars().all()


@router.post(
    "/experiments/{experiment_id}/results",
    response_model=ExperimentResultResponse,
    status_code=status.HTTP_201_CREATED,
)
async def add_experiment_result(
    experiment_id: uuid.UUID,
    request: ExperimentResultCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    exp_result = await db.execute(
        select(Experiment).where(Experiment.id == experiment_id)
    )
    if not exp_result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Experiment not found")

    result = ExperimentResult(
        experiment_id=experiment_id,
        verified_by=user.id,
        **request.model_dump(),
    )
    db.add(result)
    await db.flush()
    return result


# --- Dashboard ---


@router.get("/dashboard", response_model=PipelineDashboard)
async def pipeline_dashboard(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    org_id = user.organization_id

    total = (
        await db.execute(
            select(func.count()).where(ResearchProject.organization_id == org_id)
        )
    ).scalar()

    stage_result = await db.execute(
        select(ResearchProject.stage, func.count())
        .where(ResearchProject.organization_id == org_id)
        .group_by(ResearchProject.stage)
    )
    by_stage = {str(row[0].value): row[1] for row in stage_result.all()}

    status_result = await db.execute(
        select(ResearchProject.status, func.count())
        .where(ResearchProject.organization_id == org_id)
        .group_by(ResearchProject.status)
    )
    by_status = {str(row[0].value): row[1] for row in status_result.all()}

    total_exp = (
        await db.execute(
            select(func.count())
            .select_from(Experiment)
            .join(ResearchProject)
            .where(ResearchProject.organization_id == org_id)
        )
    ).scalar()

    active_exp = (
        await db.execute(
            select(func.count())
            .select_from(Experiment)
            .join(ResearchProject)
            .where(
                ResearchProject.organization_id == org_id,
                Experiment.status == ExperimentStatus.IN_PROGRESS,
            )
        )
    ).scalar()

    return PipelineDashboard(
        total_projects=total,
        by_stage=by_stage,
        by_status=by_status,
        total_experiments=total_exp,
        active_experiments=active_exp,
    )
