"""Persistent response-cache helpers."""

from __future__ import annotations

import shutil
from pathlib import Path

from key_value.aio.stores.filetree import (
    FileTreeStore,
    FileTreeV1CollectionSanitizationStrategy,
    FileTreeV1KeySanitizationStrategy,
)


def create_cache_store(cache_directory: Path) -> FileTreeStore:
    """Create a safe persistent cache store rooted at ``cache_directory``."""
    cache_directory.mkdir(parents=True, exist_ok=True)
    return FileTreeStore(
        data_directory=cache_directory,
        key_sanitization_strategy=FileTreeV1KeySanitizationStrategy(cache_directory),
        collection_sanitization_strategy=FileTreeV1CollectionSanitizationStrategy(
            cache_directory
        ),
    )


def invalidate_cache(cache_directory: Path) -> None:
    """Remove every cached response after a successful document synchronization."""
    if cache_directory.exists():
        shutil.rmtree(cache_directory)
