"""Drug discovery API routes."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from pharmamind.auth.dependencies import get_current_user
from pharmamind.database import get_db
from pharmamind.drug_discovery.molecular_analysis import (
    analyze_molecule,
    check_pains_filters,
    compute_similarity,
)
from pharmamind.drug_discovery.lead_optimization import predict_admet
from pharmamind.models.compounds import Compound, CompoundProperty, CompoundScreeningResult
from pharmamind.models.targets import Target
from pharmamind.models.users import User
from pharmamind.schemas.compounds import (
    CompoundCreate,
    CompoundListResponse,
    CompoundResponse,
    CompoundUpdate,
    ScreeningResultResponse,
)
from pharmamind.schemas.targets import TargetCreate, TargetResponse

router = APIRouter(prefix="/drug-discovery", tags=["Drug Discovery"])


# --- Compounds ---


@router.post("/compounds", response_model=CompoundResponse, status_code=status.HTTP_201_CREATED)
async def create_compound(
    request: CompoundCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Register a new compound and auto-compute molecular properties."""
    props = analyze_molecule(request.smiles)

    compound = Compound(
        name=request.name,
        smiles=request.smiles,
        inchi_key=props.inchi_key if props else None,
        molecular_formula=props.molecular_formula if props else None,
        molecular_weight=props.molecular_weight if props else None,
        source=request.source,
        therapeutic_area=request.therapeutic_area,
        cas_number=request.cas_number,
        pubchem_cid=request.pubchem_cid,
        chembl_id=request.chembl_id,
        organization_id=user.organization_id,
    )
    db.add(compound)
    await db.flush()

    if props:
        cp = CompoundProperty(
            compound_id=compound.id,
            logp=props.logp,
            hbd=props.hbd,
            hba=props.hba,
            tpsa=props.tpsa,
            rotatable_bonds=props.rotatable_bonds,
            lipinski_violations=props.lipinski_violations,
            qed_score=props.qed_score,
            synthetic_accessibility=props.synthetic_accessibility,
        )
        db.add(cp)

    await db.flush()
    await db.refresh(compound, ["properties"])
    return compound


@router.get("/compounds", response_model=CompoundListResponse)
async def list_compounds(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status_filter: str | None = None,
    search: str | None = None,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List compounds with filtering and pagination."""
    query = select(Compound).where(Compound.organization_id == user.organization_id)

    if status_filter:
        query = query.where(Compound.status == status_filter)
    if search:
        query = query.where(Compound.name.ilike(f"%{search}%"))

    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar()

    query = query.options(selectinload(Compound.properties))
    query = query.offset((page - 1) * page_size).limit(page_size)
    query = query.order_by(Compound.created_at.desc())

    result = await db.execute(query)
    compounds = result.scalars().all()

    return CompoundListResponse(items=compounds, total=total, page=page, page_size=page_size)


@router.get("/compounds/{compound_id}", response_model=CompoundResponse)
async def get_compound(
    compound_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Compound)
        .where(Compound.id == compound_id, Compound.organization_id == user.organization_id)
        .options(selectinload(Compound.properties))
    )
    compound = result.scalar_one_or_none()
    if not compound:
        raise HTTPException(status_code=404, detail="Compound not found")
    return compound


@router.patch("/compounds/{compound_id}", response_model=CompoundResponse)
async def update_compound(
    compound_id: uuid.UUID,
    request: CompoundUpdate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Compound).where(
            Compound.id == compound_id, Compound.organization_id == user.organization_id
        )
    )
    compound = result.scalar_one_or_none()
    if not compound:
        raise HTTPException(status_code=404, detail="Compound not found")

    for field, value in request.model_dump(exclude_unset=True).items():
        setattr(compound, field, value)

    await db.flush()
    await db.refresh(compound, ["properties"])
    return compound


# --- Analysis Endpoints ---


class MoleculeAnalysisRequest(BaseModel):
    smiles: str


class MoleculeAnalysisResponse(BaseModel):
    molecular_weight: float
    molecular_formula: str
    logp: float
    hbd: int
    hba: int
    tpsa: float
    rotatable_bonds: int
    lipinski_violations: int
    qed_score: float
    synthetic_accessibility: float
    inchi_key: str
    pains_alerts: list[str]
    admet: dict


@router.post("/analyze", response_model=MoleculeAnalysisResponse)
async def analyze_compound(request: MoleculeAnalysisRequest):
    """Analyze a molecule from its SMILES — no auth required for quick analysis."""
    props = analyze_molecule(request.smiles)
    if props is None:
        raise HTTPException(status_code=400, detail="Invalid SMILES string")

    pains = check_pains_filters(request.smiles)
    admet = predict_admet(request.smiles)

    return MoleculeAnalysisResponse(
        molecular_weight=props.molecular_weight,
        molecular_formula=props.molecular_formula,
        logp=props.logp,
        hbd=props.hbd,
        hba=props.hba,
        tpsa=props.tpsa,
        rotatable_bonds=props.rotatable_bonds,
        lipinski_violations=props.lipinski_violations,
        qed_score=props.qed_score,
        synthetic_accessibility=props.synthetic_accessibility,
        inchi_key=props.inchi_key,
        pains_alerts=pains,
        admet=admet,
    )


class SimilarityRequest(BaseModel):
    smiles_a: str
    smiles_b: str


class SimilarityResponse(BaseModel):
    tanimoto_similarity: float


@router.post("/similarity", response_model=SimilarityResponse)
async def calculate_similarity(request: SimilarityRequest):
    """Calculate Tanimoto similarity between two molecules."""
    sim = compute_similarity(request.smiles_a, request.smiles_b)
    return SimilarityResponse(tanimoto_similarity=round(sim, 4))


# --- Targets ---


@router.post("/targets", response_model=TargetResponse, status_code=status.HTTP_201_CREATED)
async def create_target(
    request: TargetCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    target = Target(
        **request.model_dump(),
        organization_id=user.organization_id,
    )
    db.add(target)
    await db.flush()
    return target


@router.get("/targets", response_model=list[TargetResponse])
async def list_targets(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Target)
        .where(Target.organization_id == user.organization_id)
        .order_by(Target.created_at.desc())
    )
    return result.scalars().all()


@router.get("/targets/{target_id}", response_model=TargetResponse)
async def get_target(
    target_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Target).where(
            Target.id == target_id, Target.organization_id == user.organization_id
        )
    )
    target = result.scalar_one_or_none()
    if not target:
        raise HTTPException(status_code=404, detail="Target not found")
    return target
