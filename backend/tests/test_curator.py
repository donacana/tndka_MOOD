from app.services.curator import MockCurator
from app.services.image_features import ExtractedFeatures


def test_mock_curator_returns_required_fields() -> None:
    features = ExtractedFeatures(
        brightness=24.0,
        saturation=18.0,
        warmth=-5.0,
        spatiality="고요하고 평면적인 공간",
        objects=["창가", "비"],
        moods=["고독", "멜랑콜리"],
        keywords=["창가", "비", "고독", "멜랑콜리"],
    )
    result = MockCurator().analyze(features, "rain-window.jpg")

    assert result["mode"] == "mock"
    assert result["work"]["title"]
    assert len(result["music"]) == 3
    assert "실제 원문" in result["work"]["source_note"]
