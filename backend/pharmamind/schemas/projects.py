"""R&D project schemas."""

import uuid
from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel

from pharmamind.models.projects import ExperimentStatus, ProjectStage, ProjectStatus


class ProjectCreate(BaseModel):
    name: str
    code: str
    description: Optional[str] = None
    therapeutic_area: str
    indication: Optional[str] = None
    stage: ProjectStage = ProjectStage.TARGET_DISCOVERY
    target_id: Optional[uuid.UUID] = None
    compound_id: Optional[uuid.UUID] = None
    budget: Optional[float] = None
    start_date: Optional[date] = None
    target_date: Optional[date] = None


class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    stage: Optional[ProjectStage] = None
    status: Optional[ProjectStatus] = None
    budget: Optional[float] = None
    target_date: Optional[date] = None


class ExperimentCreate(BaseModel):
    title: str
    hypothesis: Optional[str] = None
    protocol: Optional[str] = None
    parameters: dict = {}
    tags: Optional[list[str]] = None


class ExperimentResultCreate(BaseModel):
    result_type: str
    value: Optional[float] = None
    unit: Optional[str] = None
    data: dict = {}
    conclusion: Optional[str] = None


class ExperimentResultResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: uuid.UUID
    result_type: str
    value: Optional[float] = None
    unit: Optional[str] = None
    data: dict
    conclusion: Optional[str] = None
    created_at: datetime


class ExperimentResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: uuid.UUID
    title: str
    hypothesis: Optional[str] = None
    status: ExperimentStatus
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    tags: Optional[list[str]] = None
    created_at: datetime
    results: list[ExperimentResultResponse] = []


class ProjectResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: uuid.UUID
    name: str
    code: str
    description: Optional[str] = None
    therapeutic_area: str
    indication: Optional[str] = None
    stage: ProjectStage
    status: ProjectStatus
    budget: Optional[float] = None
    start_date: Optional[date] = None
    target_date: Optional[date] = None
    created_at: datetime


class PipelineDashboard(BaseModel):
    total_projects: int
    by_stage: dict[str, int]
    by_status: dict[str, int]
    total_experiments: int
    active_experiments: int
