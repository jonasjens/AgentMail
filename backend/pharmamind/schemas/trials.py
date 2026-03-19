"""Clinical trial schemas."""

import uuid
from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel

from pharmamind.models.trials import SeverityGrade, TrialPhase, TrialStatus


class TrialCreate(BaseModel):
    title: str
    protocol_number: str
    phase: TrialPhase
    indication: str
    compound_id: Optional[uuid.UUID] = None
    sponsor: Optional[str] = None
    principal_investigator: Optional[str] = None
    target_enrollment: Optional[int] = None
    start_date: Optional[date] = None
    estimated_end_date: Optional[date] = None
    primary_endpoint: Optional[str] = None
    secondary_endpoints: Optional[list[str]] = None
    inclusion_criteria: dict = {}
    exclusion_criteria: dict = {}


class TrialUpdate(BaseModel):
    status: Optional[TrialStatus] = None
    current_enrollment: Optional[int] = None
    principal_investigator: Optional[str] = None
    estimated_end_date: Optional[date] = None


class TrialSiteResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: uuid.UUID
    site_name: str
    site_number: str
    country: str
    city: Optional[str] = None
    investigator: Optional[str] = None
    status: str
    enrolled_patients: int
    target_patients: Optional[int] = None


class PatientCohortResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: uuid.UUID
    cohort_name: str
    arm: str
    target_size: int
    enrolled: int
    demographics: dict
    biomarkers: dict


class AdverseEventCreate(BaseModel):
    event_term: str
    severity: SeverityGrade
    serious: bool = False
    expected: bool = False
    causality: Optional[str] = None
    outcome: Optional[str] = None
    onset_date: Optional[date] = None
    narrative: Optional[str] = None
    site_id: Optional[uuid.UUID] = None


class AdverseEventResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: uuid.UUID
    event_term: str
    meddra_code: Optional[str] = None
    severity: SeverityGrade
    serious: bool
    expected: bool
    causality: Optional[str] = None
    outcome: Optional[str] = None
    onset_date: Optional[date] = None
    resolution_date: Optional[date] = None
    created_at: datetime


class TrialResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: uuid.UUID
    title: str
    protocol_number: str
    nct_id: Optional[str] = None
    phase: TrialPhase
    status: TrialStatus
    indication: str
    sponsor: Optional[str] = None
    principal_investigator: Optional[str] = None
    target_enrollment: Optional[int] = None
    current_enrollment: int
    start_date: Optional[date] = None
    estimated_end_date: Optional[date] = None
    primary_endpoint: Optional[str] = None
    created_at: datetime


class TrialDashboard(BaseModel):
    total_trials: int
    by_phase: dict[str, int]
    by_status: dict[str, int]
    total_enrollment: int
    adverse_events_summary: dict[str, int]
