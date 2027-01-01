from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from backend.app.config import load_settings
from backend.app.scoring import bounded_top_k, cosine_similarity, diversity_penalty, round_score


def test_cosine_similarity_handles_zero_vectors() -> None:
    zeros = np.zeros(4, dtype=np.float32)
    ones = np.ones(4, dtype=np.float32)
    assert cosine_similarity(zeros, ones) == 0.0
    assert cosine_similarity(ones, ones) == pytest.approx(1.0)


def test_diversity_penalty_is_negative_for_similar_candidates() -> None:
    vector = np.array([1.0, 0.0, 0.0], dtype=np.float32)
    penalty = diversity_penalty(vector, vector, vector, ["rain"], ["rain"], ["jazz"])
    assert penalty < 0


def test_bounded_top_k_and_round_score() -> None:
    assert bounded_top_k(0) == 1
    assert bounded_top_k(99, max_value=12) == 12
    assert round_score(float("nan")) == 0.0
    assert round_score(0.123456) == 0.1235


def test_root_dir_env_rebases_default_data_paths(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("FAIRS_ROOT_DIR", str(tmp_path))
    monkeypatch.delenv("FAIRS_DATA_DIR", raising=False)
    monkeypatch.delenv("FAIRS_ITEMS_PATH", raising=False)
    monkeypatch.delenv("FAIRS_CORPUS_DIR", raising=False)
    monkeypatch.delenv("FAIRS_EMBEDDINGS_DIR", raising=False)
    monkeypatch.delenv("FAIRS_CONTENT_EMBEDDINGS_PATH", raising=False)
    monkeypatch.delenv("FAIRS_NEURAL_EMBEDDINGS_PATH", raising=False)
    monkeypatch.delenv("FAIRS_RAW_NEURAL_EMBEDDINGS_PATH", raising=False)
    monkeypatch.delenv("FAIRS_PARCELLATION_PATH", raising=False)

    settings = load_settings()
    assert settings.root_dir == tmp_path
    assert settings.data_dir == tmp_path / "data"
    assert settings.items_path == tmp_path / "data" / "items.json"
    assert settings.corpus_dir == tmp_path / "corpus"
    assert settings.content_embeddings_path == tmp_path / "data" / "embeddings" / "content_embeddings.npz"
