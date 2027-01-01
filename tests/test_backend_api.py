from __future__ import annotations

from fastapi.testclient import TestClient

from backend.app.data_store import DataStore
from backend.app.main import create_app
from backend.app.service import BackendService


def test_health_counts_reference_anchors(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert payload["items_total"] == 4
    assert payload["references_total"] == 2
    assert payload["queryable_total"] == 4


def test_query_and_explain_round_trip(client: TestClient) -> None:
    query = client.post(
        "/query",
        json={
            "input_a_id": "anchor-feel",
            "input_b_id": "anchor-about",
            "top_k": 2,
        },
    )
    assert query.status_code == 200
    payload = query.json()
    assert payload["input_a_id"] == "anchor-feel"
    assert len(payload["results"]) == 2
    result_id = payload["results"][0]["item"]["id"]

    explain = client.post(
        "/explain",
        json={"input_a_id": "anchor-feel", "result_id": result_id, "include_vertex_data": False},
    )
    assert explain.status_code == 200
    body = explain.json()
    assert body["result_id"] == result_id
    assert body["regions"]
    assert "top_region_score" in body["stats"]


def test_unknown_item_returns_404(client: TestClient) -> None:
    response = client.get("/items/does-not-exist")
    assert response.status_code == 404


def test_same_query_anchors_are_rejected(client: TestClient) -> None:
    response = client.post(
        "/query",
        json={"input_a_id": "anchor-feel", "input_b_id": "anchor-feel"},
    )
    assert response.status_code == 400


def test_frontend_null_query_payload_is_rejected(client: TestClient) -> None:
    response = client.post(
        "/query",
        json={"input_a_id": None, "input_b_id": None, "query_text": "rain | jazz", "top_k": 3},
    )
    assert response.status_code == 422


def test_missing_catalog_starts_with_empty_health(empty_settings) -> None:
    store = DataStore(cfg=empty_settings)
    service = BackendService(store=store, cfg=empty_settings)
    app = create_app(cfg=empty_settings, store=store)
    with TestClient(app) as client:
        health = client.get("/health")
        items = client.get("/items")
        parcellation = client.get("/brain/parcellation")

    assert health.status_code == 200
    assert health.json()["items_total"] == 0
    assert health.json()["references_total"] == 0
    assert items.status_code == 200
    assert items.json() == {"items": []}
    assert parcellation.status_code == 200
    assert parcellation.json()["total_vertices"] == 20484
    assert service.get_health()["queryable_total"] == 0


def test_activation_accepts_1d_raw_vectors(fixture_settings) -> None:
    import numpy as np

    raw_path = fixture_settings.raw_neural_embeddings_path
    with np.load(raw_path) as payload:
        arrays = {key: payload[key][0] for key in payload.files}
    np.savez(raw_path, **arrays)

    store = DataStore(cfg=fixture_settings)
    activations = store.item_activations("clip-match")
    assert activations["stats"]["time_windows"] == 1
    assert activations["stats"]["vertex_count"] == 64
