"""Clinical trial models."""

import uuid
from datetime import date, datetime
from typing import Optional

from sqlalchemy import Date, DateTime, Enum, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from pharmamind.models.base import Base

import enum


class TrialPhase(str, enum.Enum):
    PRECLINICAL = "preclinical"
    PHASE_1 = "phase_1"
    PHASE_2 = "phase_2"
    PHASE_3 = "phase_3"
    PHASE_4 = "phase_4"
    APPROVED = "approved"


class TrialStatus(str, enum.Enum):
    PLANNING = "planning"
    RECRUITING = "recruiting"
    ACTIVE = "active"
    COMPLETED = "completed"
    SUSPENDED = "suspended"
    TERMINATED = "terminated"
    WITHDRAWN = "withdrawn"


class ClinicalTrial(Base):
    __tablename__ = "clinical_trials"

    title: Mapped[str] = mapped_column(String(1000), nullable=False)
    protocol_number: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    nct_id: Mapped[Optional[str]] = mapped_column(String(20), nullable=True, unique=True)
    phase: Mapped[TrialPhase] = mapped_column(Enum(TrialPhase), nullable=False)
    status: Mapped[TrialStatus] = mapped_column(Enum(TrialStatus), default=TrialStatus.PLANNING)
    indication: Mapped[str] = mapped_column(String(500), nullable=False)
    compound_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("compounds.id"), nullable=True
    )
    sponsor: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    principal_investigator: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    target_enrollment: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    current_enrollment: Mapped[int] = mapped_column(Integer, default=0)
    start_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    estimated_end_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    primary_endpoint: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    secondary_endpoints: Mapped[Optional[list[str]]] = mapped_column(ARRAY(String), nullable=True)
    inclusion_criteria: Mapped[dict] = mapped_column(JSONB, default=dict)
    exclusion_criteria: Mapped[dict] = mapped_column(JSONB, default=dict)
    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False
    )
    metadata_: Mapped[dict] = mapped_column("metadata", JSONB, default=dict)

    sites: Mapped[list["TrialSite"]] = relationship(back_populates="trial")
    cohorts: Mapped[list["PatientCohort"]] = relationship(back_populates="trial")
    adverse_events: Mapped[list["AdverseEvent"]] = relationship(back_populates="trial")


class TrialSite(Base):
    __tablename__ = "trial_sites"

    trial_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("clinical_trials.id"), nullable=False
    )
    site_name: Mapped[str] = mapped_column(String(500), nullable=False)
    site_number: Mapped[str] = mapped_column(String(50), nullable=False)
    country: Mapped[str] = mapped_column(String(100), nullable=False)
    city: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    investigator: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="active")
    enrolled_patients: Mapped[int] = mapped_column(Integer, default=0)
    target_patients: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    irb_approval_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)

    trial: Mapped[ClinicalTrial] = relationship(back_populates="sites")


class PatientCohort(Base):
    __tablename__ = "patient_cohorts"

    trial_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("clinical_trials.id"), nullable=False
    )
    cohort_name: Mapped[str] = mapped_column(String(200), nullable=False)
    arm: Mapped[str] = mapped_column(String(100), nullable=False)  # treatment / placebo / control
    target_size: Mapped[int] = mapped_column(Integer, nullable=False)
    enrolled: Mapped[int] = mapped_column(Integer, default=0)
    demographics: Mapped[dict] = mapped_column(JSONB, default=dict)
    biomarkers: Mapped[dict] = mapped_column(JSONB, default=dict)
    stratification_factors: Mapped[dict] = mapped_column(JSONB, default=dict)

    trial: Mapped[ClinicalTrial] = relationship(back_populates="cohorts")


class SeverityGrade(str, enum.Enum):
    MILD = "mild"
    MODERATE = "moderate"
    SEVERE = "severe"
    LIFE_THREATENING = "life_threatening"
    FATAL = "fatal"


class AdverseEvent(Base):
    __tablename__ = "adverse_events"

    trial_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("clinical_trials.id"), nullable=False
    )
    event_term: Mapped[str] = mapped_column(String(500), nullable=False)
    meddra_code: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    severity: Mapped[SeverityGrade] = mapped_column(Enum(SeverityGrade), nullable=False)
    serious: Mapped[bool] = mapped_column(default=False)
    expected: Mapped[bool] = mapped_column(default=False)
    causality: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    outcome: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    onset_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    resolution_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    site_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("trial_sites.id"), nullable=True
    )
    narrative: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    reporter: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    trial: Mapped[ClinicalTrial] = relationship(back_populates="adverse_events")
