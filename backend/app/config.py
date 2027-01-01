from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[2]


def _env_float(name: str, default: float) -> float:
    value = os.getenv(name)
    return float(value) if value is not None else default


def _env_int(name: str, default: int) -> int:
    value = os.getenv(name)
    return int(value) if value is not None else default


def _env_path(name: str, default: Path, *, root_dir: Path) -> Path:
    value = os.getenv(name)
    if value is None:
        return default
    path = Path(value).expanduser()
    if not path.is_absolute():
        path = root_dir / path
    return path


def load_settings() -> "Settings":
    root_dir = _env_path("FAIRS_ROOT_DIR", ROOT_DIR, root_dir=ROOT_DIR)
    data_dir = _env_path("FAIRS_DATA_DIR", root_dir / "data", root_dir=root_dir)
    embeddings_dir = _env_path(
        "FAIRS_EMBEDDINGS_DIR",
        data_dir / "embeddings",
        root_dir=root_dir,
    )
    return Settings(
        root_dir=root_dir,
        data_dir=data_dir,
        corpus_dir=_env_path("FAIRS_CORPUS_DIR", root_dir / "corpus", root_dir=root_dir),
        items_path=_env_path("FAIRS_ITEMS_PATH", data_dir / "items.json", root_dir=root_dir),
        embeddings_dir=embeddings_dir,
        content_embeddings_path=_env_path(
            "FAIRS_CONTENT_EMBEDDINGS_PATH",
            embeddings_dir / "content_embeddings.npz",
            root_dir=root_dir,
        ),
        neural_embeddings_path=_env_path(
            "FAIRS_NEURAL_EMBEDDINGS_PATH",
            embeddings_dir / "neural_embeddings_pooled.npz",
            root_dir=root_dir,
        ),
        raw_neural_embeddings_path=_env_path(
            "FAIRS_RAW_NEURAL_EMBEDDINGS_PATH",
            embeddings_dir / "neural_embeddings_raw.npz",
            root_dir=root_dir,
        ),
        parcellation_path=_env_path(
            "FAIRS_PARCELLATION_PATH",
            data_dir / "parcellation.json",
            root_dir=root_dir,
        ),
        alpha=_env_float("FAIRS_ALPHA", 0.4),
        beta=_env_float("FAIRS_BETA", 0.4),
        gamma=_env_float("FAIRS_GAMMA", 0.2),
        default_top_k=_env_int("FAIRS_TOP_K", 6),
        max_top_k=_env_int("FAIRS_MAX_TOP_K", 12),
    )


@dataclass(frozen=True)
class Settings:
    root_dir: Path = ROOT_DIR
    data_dir: Path = ROOT_DIR / "data"
    corpus_dir: Path = ROOT_DIR / "corpus"
    items_path: Path = ROOT_DIR / "data" / "items.json"
    embeddings_dir: Path = ROOT_DIR / "data" / "embeddings"
    content_embeddings_path: Path = ROOT_DIR / "data" / "embeddings" / "content_embeddings.npz"
    neural_embeddings_path: Path = ROOT_DIR / "data" / "embeddings" / "neural_embeddings_pooled.npz"
    raw_neural_embeddings_path: Path = ROOT_DIR / "data" / "embeddings" / "neural_embeddings_raw.npz"
    parcellation_path: Path = ROOT_DIR / "data" / "parcellation.json"
    alpha: float = 0.4
    beta: float = 0.4
    gamma: float = 0.2
    default_top_k: int = 6
    max_top_k: int = 12


settings = load_settings()
