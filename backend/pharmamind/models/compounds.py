"""Drug compound and screening models."""

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Enum, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from pharmamind.models.base import Base

import enum


class CompoundStatus(str, enum.Enum):
    DISCOVERED = "discovered"
    SCREENING = "screening"
    HIT = "hit"
    LEAD = "lead"
    OPTIMIZED = "optimized"
    PRECLINICAL = "preclinical"
    CLINICAL = "clinical"
    APPROVED = "approved"
    WITHDRAWN = "withdrawn"


class Compound(Base):
    __tablename__ = "compounds"

    name: Mapped[str] = mapped_column(String(500), nullable=False, index=True)
    smiles: Mapped[str] = mapped_column(Text, nullable=False)
    inchi_key: Mapped[Optional[str]] = mapped_column(String(27), unique=True, nullable=True)
    molecular_formula: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    molecular_weight: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    status: Mapped[CompoundStatus] = mapped_column(
        Enum(CompoundStatus), default=CompoundStatus.DISCOVERED
    )
    source: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    cas_number: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    pubchem_cid: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    chembl_id: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    therapeutic_area: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False
    )
    metadata_: Mapped[dict] = mapped_column("metadata", JSONB, default=dict)

    properties: Mapped[list["CompoundProperty"]] = relationship(back_populates="compound")
    screening_results: Mapped[list["CompoundScreeningResult"]] = relationship(
        back_populates="compound"
    )


class CompoundProperty(Base):
    """ADMET and physicochemical properties."""

    __tablename__ = "compound_properties"

    compound_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("compounds.id"), nullable=False
    )

    # Lipinski's Rule of Five
    logp: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    hbd: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)  # H-bond donors
    hba: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)  # H-bond acceptors
    tpsa: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    rotatable_bonds: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    # ADMET predictions
    absorption_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    distribution_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    metabolism_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    excretion_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    toxicity_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    # Drug-likeness
    qed_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    lipinski_violations: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    synthetic_accessibility: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    # Solubility
    solubility_class: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    compound: Mapped[Compound] = relationship(back_populates="properties")


class CompoundScreeningResult(Base):
    """Virtual and wet-lab screening results."""

    __tablename__ = "compound_screening_results"

    compound_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("compounds.id"), nullable=False
    )
    target_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("targets.id"), nullable=True
    )
    assay_type: Mapped[str] = mapped_column(String(100), nullable=False)
    screening_type: Mapped[str] = mapped_column(
        String(50), default="virtual"
    )  # virtual | wet_lab
    binding_affinity: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    ic50: Mapped[Optional[float]] = mapped_column(Float, nullable=True)  # nM
    ec50: Mapped[Optional[float]] = mapped_column(Float, nullable=True)  # nM
    selectivity_index: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    hit: Mapped[bool] = mapped_column(default=False)
    confidence: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    raw_data: Mapped[dict] = mapped_column(JSONB, default=dict)

    compound: Mapped[Compound] = relationship(back_populates="screening_results")
