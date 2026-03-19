"""Target schemas."""

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel

from pharmamind.models.targets import TargetType, ValidationStatus


class TargetCreate(BaseModel):
    name: str
    gene_symbol: Optional[str] = None
    uniprot_id: Optional[str] = None
    target_type: TargetType = TargetType.PROTEIN
    organism: str = "Homo sapiens"
    description: Optional[str] = None


class TargetResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: uuid.UUID
    name: str
    gene_symbol: Optional[str] = None
    uniprot_id: Optional[str] = None
    target_type: TargetType
    organism: str
    validation_status: ValidationStatus
    druggability_score: Optional[float] = None
    confidence_score: Optional[float] = None
    known_drugs: Optional[list[str]] = None
    description: Optional[str] = None
    created_at: datetime


class DiseaseAssociationResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: uuid.UUID
    disease_name: str
    disease_id: Optional[str] = None
    association_type: str
    evidence_score: Optional[float] = None
    publications: Optional[list[str]] = None
