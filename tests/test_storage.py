from __future__ import annotations

from pathlib import Path

from backend.storage import DatabasePaths, FairsDatabase, FairsRepository


def test_storage_package_exports_match_implementations() -> None:
    from backend.storage import db, repository

    assert db.FairsDatabase is FairsDatabase
    assert repository.FairsRepository is FairsRepository


def test_repository_round_trip(tmp_path: Path) -> None:
    database = FairsDatabase(tmp_path / "fairs.db")
    repo = FairsRepository(database)
    repo.initialize()
    repo.upsert_item(
        {
            "id": "clip-1",
            "title": "Clip One",
            "source": "fixture",
            "type": "audio",
            "description": "demo",
            "modalities": ["audio"],
            "tags": ["rain"],
            "is_reference_anchor": True,
        }
    )
    repo.upsert_demo_query(
        {
            "id": "q1",
            "label": "Rain jazz",
            "description": "demo query",
            "input_a_id": "clip-1",
            "input_b_id": "clip-1",
        }
    )

    summary = repo.dataset_summary()
    assert summary["items_total"] == 1
    assert summary["demo_queries_total"] == 1
    assert DatabasePaths.from_root(tmp_path).db_path.name == "fairs_commons.db"
