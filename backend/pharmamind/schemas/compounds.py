"""Compound schemas."""

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

from pharmamind.models.compounds import CompoundStatus


class CompoundCreate(BaseModel):
    name: str
    smiles: str
    source: Optional[str] = None
    therapeutic_area: Optional[str] = None
    cas_number: Optional[str] = None
    pubchem_cid: Optional[int] = None
    chembl_id: Optional[str] = None


class CompoundUpdate(BaseModel):
    name: Optional[str] = None
    status: Optional[CompoundStatus] = None
    therapeutic_area: Optional[str] = None


class CompoundPropertyResponse(BaseModel):
    model_config = {"from_attributes": True}

    logp: Optional[float] = None
    hbd: Optional[int] = None
    hba: Optional[int] = None
    tpsa: Optional[float] = None
    rotatable_bonds: Optional[int] = None
    absorption_score: Optional[float] = None
    distribution_score: Optional[float] = None
    metabolism_score: Optional[float] = None
    excretion_score: Optional[float] = None
    toxicity_score: Optional[float] = None
    qed_score: Optional[float] = None
    lipinski_violations: Optional[int] = None
    synthetic_accessibility: Optional[float] = None


class CompoundResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: uuid.UUID
    name: str
    smiles: str
    inchi_key: Optional[str] = None
    molecular_formula: Optional[str] = None
    molecular_weight: Optional[float] = None
    status: CompoundStatus
    source: Optional[str] = None
    therapeutic_area: Optional[str] = None
    created_at: datetime
    properties: list[CompoundPropertyResponse] = []


class CompoundListResponse(BaseModel):
    items: list[CompoundResponse]
    total: int
    page: int
    page_size: int


class ScreeningRequest(BaseModel):
    compound_ids: list[uuid.UUID]
    target_id: uuid.UUID
    assay_type: str = "binding_affinity"


class ScreeningResultResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: uuid.UUID
    compound_id: uuid.UUID
    target_id: Optional[uuid.UUID] = None
    assay_type: str
    screening_type: str
    binding_affinity: Optional[float] = None
    ic50: Optional[float] = None
    ec50: Optional[float] = None
    selectivity_index: Optional[float] = None
    hit: bool
    confidence: Optional[float] = None
