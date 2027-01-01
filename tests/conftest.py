from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

from backend.app.config import Settings
from backend.app.data_store import DataStore
from backend.app.main import create_app
from backend.app.service import BackendService


VERTEX_COUNT = 64


def _item(item_id: str, title: str, *, anchor: bool = False, tags: list[str] | None = None) -> dict:
    return {
        "id": item_id,
        "title": title,
        "source": "fixture",
        "modalities": ["audio"],
        "type": "audio",
        "description": f"{title} description",
        "is_reference_anchor": anchor,
        "tags": tags or [],
        "vibe_label": "calm",
    }


@pytest.fixture
def fixture_settings(tmp_path: Path) -> Settings:
    data_dir = tmp_path / "data"
    embeddings_dir = data_dir / "embeddings"
    corpus_dir = tmp_path / "corpus"
    embeddings_dir.mkdir(parents=True)
    corpus_dir.mkdir()

    items = [
        _item("anchor-feel", "Feel Anchor", anchor=True, tags=["rain"]),
        _item("anchor-about", "About Anchor", anchor=True, tags=["jazz"]),
        _item("clip-match", "Match Clip", tags=["piano"]),
        _item("clip-other", "Other Clip", tags=["drums"]),
    ]
    (data_dir / "items.json").write_text(json.dumps(items), encoding="utf-8")
    (data_dir / "parcellation.json").write_text(
        json.dumps(
            {
                "Visual Cortex": {"start": 0, "stop": 16},
                "Auditory Cortex": {"start": 16, "stop": 32},
                "Language Network": {"start": 32, "stop": 48},
                "Association Cortex": {"start": 48, "stop": 64},
            }
        ),
        encoding="utf-8",
    )

    rng = np.random.default_rng(7)
    content = {item["id"]: rng.normal(size=8).astype(np.float32) for item in items}
    neural = {item["id"]: rng.normal(size=8).astype(np.float32) for item in items}
    raw = {item["id"]: rng.normal(size=(3, VERTEX_COUNT)).astype(np.float32) for item in items}
    np.savez(embeddings_dir / "content_embeddings.npz", **content)
    np.savez(embeddings_dir / "neural_embeddings_pooled.npz", **neural)
    np.savez(embeddings_dir / "neural_embeddings_raw.npz", **raw)

    return Settings(
        root_dir=tmp_path,
        data_dir=data_dir,
        corpus_dir=corpus_dir,
        items_path=data_dir / "items.json",
        embeddings_dir=embeddings_dir,
        content_embeddings_path=embeddings_dir / "content_embeddings.npz",
        neural_embeddings_path=embeddings_dir / "neural_embeddings_pooled.npz",
        raw_neural_embeddings_path=embeddings_dir / "neural_embeddings_raw.npz",
        parcellation_path=data_dir / "parcellation.json",
        default_top_k=3,
        max_top_k=12,
    )


@pytest.fixture
def empty_settings(tmp_path: Path) -> Settings:
    data_dir = tmp_path / "missing-data"
    corpus_dir = tmp_path / "corpus"
    corpus_dir.mkdir()
    return Settings(
        root_dir=tmp_path,
        data_dir=data_dir,
        corpus_dir=corpus_dir,
        items_path=data_dir / "items.json",
        embeddings_dir=data_dir / "embeddings",
        content_embeddings_path=data_dir / "embeddings" / "content_embeddings.npz",
        neural_embeddings_path=data_dir / "embeddings" / "neural_embeddings_pooled.npz",
        raw_neural_embeddings_path=data_dir / "embeddings" / "neural_embeddings_raw.npz",
        parcellation_path=data_dir / "parcellation.json",
    )


@pytest.fixture
def store(fixture_settings: Settings) -> DataStore:
    return DataStore(cfg=fixture_settings)


@pytest.fixture
def service(store: DataStore, fixture_settings: Settings) -> BackendService:
    return BackendService(store=store, cfg=fixture_settings)


@pytest.fixture
def client(store: DataStore, fixture_settings: Settings):
    from fastapi.testclient import TestClient

    app = create_app(cfg=fixture_settings, store=store)
    with TestClient(app) as test_client:
        yield test_client
