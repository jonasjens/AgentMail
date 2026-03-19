"""Predictive analytics for clinical and business outcomes."""

from dataclasses import dataclass
from datetime import date, timedelta
from typing import Optional

import numpy as np


@dataclass
class EnrollmentForecast:
    trial_id: str
    current_enrollment: int
    target_enrollment: int
    predicted_completion_date: date
    confidence_interval: tuple[date, date]
    weekly_rate: float
    at_risk: bool


@dataclass
class SuccessProbability:
    trial_id: str
    phase: str
    probability_of_success: float
    benchmark_rate: float
    factors: dict


# Historical phase transition rates (industry benchmarks)
PHASE_SUCCESS_RATES = {
    "preclinical": 0.10,
    "phase_1": 0.52,
    "phase_2": 0.29,
    "phase_3": 0.58,
}


def forecast_enrollment(
    current_enrollment: int,
    target_enrollment: int,
    start_date: date,
    num_sites: int,
    weekly_rate_per_site: float = 0.5,
) -> EnrollmentForecast:
    """Forecast trial enrollment completion date."""
    remaining = target_enrollment - current_enrollment
    if remaining <= 0:
        return EnrollmentForecast(
            trial_id="",
            current_enrollment=current_enrollment,
            target_enrollment=target_enrollment,
            predicted_completion_date=date.today(),
            confidence_interval=(date.today(), date.today()),
            weekly_rate=0,
            at_risk=False,
        )

    weekly_rate = num_sites * weekly_rate_per_site
    if weekly_rate <= 0:
        weekly_rate = 1.0

    weeks_remaining = remaining / weekly_rate
    predicted_date = date.today() + timedelta(weeks=weeks_remaining)

    # Confidence interval (±20%)
    ci_low = date.today() + timedelta(weeks=weeks_remaining * 0.8)
    ci_high = date.today() + timedelta(weeks=weeks_remaining * 1.4)

    return EnrollmentForecast(
        trial_id="",
        current_enrollment=current_enrollment,
        target_enrollment=target_enrollment,
        predicted_completion_date=predicted_date,
        confidence_interval=(ci_low, ci_high),
        weekly_rate=round(weekly_rate, 2),
        at_risk=weeks_remaining > 52,
    )


def predict_trial_success(
    phase: str,
    indication: str,
    enrollment_ratio: float,
    adverse_event_rate: float,
    endpoint_trend: float,
) -> SuccessProbability:
    """Predict probability of success for a clinical trial.

    Factors in:
    - Historical phase transition rates by indication
    - Enrollment performance
    - Safety profile
    - Interim efficacy signals
    """
    benchmark = PHASE_SUCCESS_RATES.get(phase, 0.3)

    # Adjust based on enrollment performance
    enrollment_factor = min(enrollment_ratio, 1.0)

    # Safety penalty
    safety_factor = max(0.5, 1.0 - adverse_event_rate * 2)

    # Efficacy signal
    efficacy_factor = 0.5 + endpoint_trend * 0.5

    # Indication modifier (oncology is harder)
    indication_modifier = 0.8 if "cancer" in indication.lower() else 1.0

    pos = benchmark * enrollment_factor * safety_factor * efficacy_factor * indication_modifier
    pos = max(0.01, min(0.99, pos))

    return SuccessProbability(
        trial_id="",
        phase=phase,
        probability_of_success=round(pos, 3),
        benchmark_rate=benchmark,
        factors={
            "enrollment_performance": round(enrollment_factor, 3),
            "safety_profile": round(safety_factor, 3),
            "efficacy_signal": round(efficacy_factor, 3),
            "indication_modifier": round(indication_modifier, 3),
        },
    )


def estimate_timeline(
    stage: str,
    therapeutic_area: str,
) -> dict:
    """Estimate remaining timeline for a drug program.

    Based on industry benchmarks from Tufts CSDD.
    """
    # Average durations in months (industry benchmarks)
    stage_durations = {
        "target_discovery": 12,
        "hit_identification": 18,
        "lead_optimization": 24,
        "preclinical": 18,
        "ind_filing": 6,
        "phase_1": 18,
        "phase_2": 30,
        "phase_3": 36,
        "nda_filing": 12,
    }

    stages_ordered = list(stage_durations.keys())
    current_idx = stages_ordered.index(stage) if stage in stages_ordered else 0

    remaining_stages = stages_ordered[current_idx:]
    remaining_months = sum(stage_durations[s] for s in remaining_stages)

    breakdown = {s: stage_durations[s] for s in remaining_stages}

    return {
        "current_stage": stage,
        "remaining_months": remaining_months,
        "remaining_years": round(remaining_months / 12, 1),
        "stage_breakdown": breakdown,
        "estimated_total_cost_millions": remaining_months * 2.5,
        "note": "Estimates based on industry averages. Actual timelines vary significantly.",
    }
