"""Tests for predictive analytics."""

from datetime import date

from pharmamind.ai_engine.predictive import (
    estimate_timeline,
    forecast_enrollment,
    predict_trial_success,
)


def test_forecast_enrollment():
    forecast = forecast_enrollment(
        current_enrollment=50,
        target_enrollment=200,
        start_date=date(2024, 1, 1),
        num_sites=10,
        weekly_rate_per_site=0.5,
    )
    assert forecast.current_enrollment == 50
    assert forecast.target_enrollment == 200
    assert forecast.weekly_rate > 0
    assert forecast.predicted_completion_date > date.today()


def test_forecast_enrollment_complete():
    forecast = forecast_enrollment(
        current_enrollment=200,
        target_enrollment=200,
        start_date=date(2024, 1, 1),
        num_sites=5,
    )
    assert forecast.predicted_completion_date <= date.today()
    assert forecast.at_risk is False


def test_predict_trial_success():
    result = predict_trial_success(
        phase="phase_2",
        indication="Type 2 Diabetes",
        enrollment_ratio=0.9,
        adverse_event_rate=0.05,
        endpoint_trend=0.7,
    )
    assert 0 < result.probability_of_success < 1
    assert result.benchmark_rate == 0.29
    assert "enrollment_performance" in result.factors


def test_predict_trial_success_oncology_harder():
    general = predict_trial_success("phase_2", "Diabetes", 1.0, 0.05, 0.5)
    oncology = predict_trial_success("phase_2", "Breast Cancer", 1.0, 0.05, 0.5)
    assert oncology.probability_of_success < general.probability_of_success


def test_estimate_timeline():
    timeline = estimate_timeline("lead_optimization", "oncology")
    assert timeline["remaining_months"] > 0
    assert timeline["remaining_years"] > 0
    assert "stage_breakdown" in timeline
    assert "lead_optimization" in timeline["stage_breakdown"]
