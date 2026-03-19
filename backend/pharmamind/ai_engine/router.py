"""AI engine API routes for predictions and analytics."""

from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from pharmamind.ai_engine.molecular_models import MolecularPropertyPredictor
from pharmamind.ai_engine.nlp_engine import BiomedicalNLP
from pharmamind.ai_engine.predictive import estimate_timeline, forecast_enrollment, predict_trial_success
from pharmamind.auth.dependencies import get_current_user
from pharmamind.models.users import User

router = APIRouter(prefix="/ai", tags=["AI Engine"])

predictor = MolecularPropertyPredictor()
nlp = BiomedicalNLP()


# --- Molecular Predictions ---


class MolPredictRequest(BaseModel):
    smiles: str


@router.post("/predict/properties")
async def predict_molecular_properties(
    request: MolPredictRequest,
    user: User = Depends(get_current_user),
):
    """Predict comprehensive molecular properties."""
    return {
        "solubility": predictor.predict_solubility(request.smiles).__dict__,
        "permeability": predictor.predict_permeability(request.smiles).__dict__,
        "toxicity": predictor.predict_toxicity(request.smiles),
        "bioavailability": predictor.predict_bioavailability(request.smiles).__dict__,
    }


# --- NLP ---


class TextAnalysisRequest(BaseModel):
    text: str


@router.post("/nlp/extract-entities")
async def extract_entities(
    request: TextAnalysisRequest,
    user: User = Depends(get_current_user),
):
    """Extract biomedical entities from text."""
    entities = nlp.extract_entities(request.text)
    return {"entities": [e.__dict__ for e in entities]}


@router.post("/nlp/extract-relationships")
async def extract_relationships(
    request: TextAnalysisRequest,
    user: User = Depends(get_current_user),
):
    """Extract entity relationships from text."""
    relationships = nlp.extract_relationships(request.text)
    return {
        "relationships": [
            {
                "subject": {"text": r.subject.text, "type": r.subject.entity_type},
                "predicate": r.predicate,
                "object": {"text": r.object.text, "type": r.object.entity_type},
                "confidence": r.confidence,
            }
            for r in relationships
        ]
    }


@router.post("/nlp/summarize")
async def summarize_text(
    request: TextAnalysisRequest,
    user: User = Depends(get_current_user),
):
    """Extract structured information from scientific text."""
    return nlp.summarize_abstract(request.text)


# --- Predictive Analytics ---


class EnrollmentForecastRequest(BaseModel):
    current_enrollment: int
    target_enrollment: int
    start_date: date
    num_sites: int
    weekly_rate_per_site: float = 0.5


@router.post("/predict/enrollment")
async def predict_enrollment(
    request: EnrollmentForecastRequest,
    user: User = Depends(get_current_user),
):
    """Forecast trial enrollment completion."""
    forecast = forecast_enrollment(
        request.current_enrollment,
        request.target_enrollment,
        request.start_date,
        request.num_sites,
        request.weekly_rate_per_site,
    )
    return {
        "current": forecast.current_enrollment,
        "target": forecast.target_enrollment,
        "predicted_completion": forecast.predicted_completion_date.isoformat(),
        "confidence_interval": {
            "low": forecast.confidence_interval[0].isoformat(),
            "high": forecast.confidence_interval[1].isoformat(),
        },
        "weekly_rate": forecast.weekly_rate,
        "at_risk": forecast.at_risk,
    }


class TrialSuccessRequest(BaseModel):
    phase: str
    indication: str
    enrollment_ratio: float = 1.0
    adverse_event_rate: float = 0.05
    endpoint_trend: float = 0.5


@router.post("/predict/trial-success")
async def predict_success(
    request: TrialSuccessRequest,
    user: User = Depends(get_current_user),
):
    """Predict probability of trial success."""
    result = predict_trial_success(
        request.phase,
        request.indication,
        request.enrollment_ratio,
        request.adverse_event_rate,
        request.endpoint_trend,
    )
    return {
        "probability_of_success": result.probability_of_success,
        "benchmark_rate": result.benchmark_rate,
        "factors": result.factors,
    }


class TimelineRequest(BaseModel):
    stage: str
    therapeutic_area: str = "general"


@router.post("/predict/timeline")
async def predict_timeline(
    request: TimelineRequest,
    user: User = Depends(get_current_user),
):
    """Estimate remaining development timeline."""
    return estimate_timeline(request.stage, request.therapeutic_area)
