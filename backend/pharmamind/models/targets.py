"""Biological target models."""

import uuid
from typing import Optional

from sqlalchemy import Enum, Float, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from pharmamind.models.base import Base

import enum


class TargetType(str, enum.Enum):
    PROTEIN = "protein"
    GENE = "gene"
    RNA = "rna"
    PATHWAY = "pathway"


class ValidationStatus(str, enum.Enum):
    HYPOTHESIS = "hypothesis"
    IN_VITRO = "in_vitro"
    IN_VIVO = "in_vivo"
    CLINICAL = "clinical"
    VALIDATED = "validated"


class Target(Base):
    __tablename__ = "targets"

    name: Mapped[str] = mapped_column(String(500), nullable=False, index=True)
    gene_symbol: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    uniprot_id: Mapped[Optional[str]] = mapped_column(String(20), nullable=True, unique=True)
    target_type: Mapped[TargetType] = mapped_column(Enum(TargetType), default=TargetType.PROTEIN)
    organism: Mapped[str] = mapped_column(String(100), default="Homo sapiens")
    sequence: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    pdb_ids: Mapped[Optional[list[str]]] = mapped_column(ARRAY(String), nullable=True)
    validation_status: Mapped[ValidationStatus] = mapped_column(
        Enum(ValidationStatus), default=ValidationStatus.HYPOTHESIS
    )
    druggability_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    confidence_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    known_drugs: Mapped[Optional[list[str]]] = mapped_column(ARRAY(String), nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False
    )
    metadata_: Mapped[dict] = mapped_column("metadata", JSONB, default=dict)

    disease_associations: Mapped[list["TargetDiseaseAssociation"]] = relationship(
        back_populates="target"
    )


class TargetDiseaseAssociation(Base):
    __tablename__ = "target_disease_associations"

    target_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("targets.id"), nullable=False
    )
    disease_name: Mapped[str] = mapped_column(String(500), nullable=False)
    disease_id: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)  # MeSH / OMIM
    association_type: Mapped[str] = mapped_column(String(100), nullable=False)
    evidence_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    evidence_sources: Mapped[dict] = mapped_column(JSONB, default=dict)
    publications: Mapped[Optional[list[str]]] = mapped_column(ARRAY(String), nullable=True)

    target: Mapped[Target] = relationship(back_populates="disease_associations")
