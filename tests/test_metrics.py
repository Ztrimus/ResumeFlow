import pytest

from zlm.utils.metrics import (
    cosine_similarity,
    jaccard_similarity,
    normalize_text,
    overlap_coefficient,
)


def test_identical_documents_score_one():
    text = "python sql machine learning"

    assert jaccard_similarity(text, text) == 1.0
    assert overlap_coefficient(text, text) == 1.0
    assert cosine_similarity(text, text) == pytest.approx(1.0)


def test_disjoint_documents_score_zero():
    left = "python sql"
    right = "welding carpentry"

    assert jaccard_similarity(left, right) == 0.0
    assert overlap_coefficient(left, right) == 0.0
    assert cosine_similarity(left, right) == pytest.approx(0.0)


def test_normalize_text_drops_stopwords_and_stems():
    words = normalize_text("The engineers are running systems")

    assert "the" not in words
    assert "are" not in words
    assert "run" in words


def test_normalize_text_removes_punctuation():
    assert normalize_text("Python, SQL!") == ["python", "sql"]
