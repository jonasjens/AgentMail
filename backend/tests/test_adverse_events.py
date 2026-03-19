"""Tests for adverse event detection."""

from pharmamind.clinical_trials.adverse_event_detector import (
    classify_severity,
    detect_safety_signals,
)


def test_classify_severity_mild():
    result = classify_severity("Patient reported mild headache after treatment.")
    assert result["severity"] == "mild"
    assert result["grade"] == 1
    assert result["serious"] is False


def test_classify_severity_severe():
    result = classify_severity("Patient was hospitalized due to severe reaction.")
    assert result["severity"] == "severe"
    assert result["grade"] == 3
    assert result["serious"] is True


def test_classify_severity_fatal():
    result = classify_severity("Patient died from cardiac arrest.")
    assert result["severity"] == "fatal"
    assert result["grade"] == 5
    assert result["requires_expedited_reporting"] is True


def test_detect_safety_signals_no_events():
    signals = detect_safety_signals([], {})
    assert signals == []


def test_detect_safety_signals_with_signal():
    events = [
        {"event_term": "nausea", "patient_id": f"P{i}"}
        for i in range(10)
    ]
    background_rates = {"nausea": 0.02}

    signals = detect_safety_signals(events, background_rates, min_cases=3)
    assert len(signals) > 0
    assert signals[0].event_term == "nausea"
    assert signals[0].relative_risk > 1.0


def test_detect_safety_signals_below_threshold():
    events = [
        {"event_term": "headache", "patient_id": "P1"},
        {"event_term": "headache", "patient_id": "P2"},
    ]
    background_rates = {"headache": 0.5}

    signals = detect_safety_signals(events, background_rates, min_cases=3)
    assert len(signals) == 0  # Below min_cases
