# ruff: noqa: S101
"""TMDB serves new entries without their release date for a while after they are created."""

import json
from typing import Any

import pytest

from src import metadata_cache, tmdb
from src.meta import Meta

TMDB_ID = 1889747


class _Response:
    status_code = 200

    def __init__(self, payload: dict[str, Any]) -> None:
        self.payload = payload

    def raise_for_status(self) -> None:
        return None

    def json(self) -> dict[str, Any]:
        return json.loads(json.dumps(self.payload))


@pytest.fixture
def fake_tmdb(monkeypatch):
    """Serve the listed release dates in turn, repeating the last one."""
    state: dict[str, Any] = {"dates": [""], "main_calls": 0}

    class _Client:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *_args):
            return None

        async def get(self, url: str, **_kwargs) -> _Response:
            if not url.endswith(f"/{TMDB_ID}"):
                return _Response({})
            dates = state["dates"]
            date = dates[min(state["main_calls"], len(dates) - 1)]
            state["main_calls"] += 1
            return _Response({"title": "Somewhere to Be", "release_date": date, "overview": "x", "original_language": "en", "genres": [{"id": 99, "name": "Documentary"}]})

    async def no_sleep(_seconds):
        return None

    async def no_anime(*_args, **_kwargs):
        return 0, "", False, ""

    monkeypatch.setattr(tmdb.httpx, "AsyncClient", _Client)
    monkeypatch.setattr(tmdb.asyncio, "sleep", no_sleep)
    monkeypatch.setattr(tmdb, "get_anime", no_anime)
    monkeypatch.setattr(tmdb, "default_config", {})
    monkeypatch.setattr(metadata_cache, "_RUN_DISABLED", False)
    return state


def _meta(tmp_path, **extra) -> Meta:
    return Meta({"tmdb_id": TMDB_ID, "category": "MOVIE", "base_dir": str(tmp_path), "path": "Somewhere.to.Be.1080p.mkv", **extra})


@pytest.mark.asyncio
@pytest.mark.usefixtures("fake_tmdb")
async def test_manual_year_stands_in_for_missing_release_date(tmp_path):
    meta = _meta(tmp_path, manual_year=2025)
    await tmdb.set_tmdb_metadata(meta, "Somewhere to Be")
    assert meta.title == "Somewhere to Be"
    assert meta.year == 2025


@pytest.mark.asyncio
async def test_retry_asks_tmdb_again_when_release_date_was_missing(fake_tmdb, tmp_path):
    fake_tmdb["dates"] = ["", "2025-12-14"]
    meta = _meta(tmp_path)
    await tmdb.set_tmdb_metadata(meta, "Somewhere to Be")
    assert meta.year == 2025
    assert fake_tmdb["main_calls"] == 2


@pytest.mark.asyncio
async def test_undated_reply_already_in_cache_is_ignored(fake_tmdb, tmp_path):
    fake_tmdb["dates"] = ["2025-12-14"]
    key = json.dumps({"category": "MOVIE", "id": TMDB_ID}, sort_keys=True)
    await metadata_cache.cache_for(tmp_path, {}).set("tmdb", "main", key, {"title": "Somewhere to Be", "release_date": "", "overview": "x"})
    meta = _meta(tmp_path)
    await tmdb.set_tmdb_metadata(meta, "Somewhere to Be")
    assert meta.year == 2025


@pytest.mark.asyncio
async def test_dated_reply_is_still_cached(fake_tmdb, tmp_path):
    fake_tmdb["dates"] = ["2025-12-14"]
    await tmdb.set_tmdb_metadata(_meta(tmp_path), "Somewhere to Be")
    await tmdb.set_tmdb_metadata(_meta(tmp_path), "Somewhere to Be")
    assert fake_tmdb["main_calls"] == 1


@pytest.mark.asyncio
@pytest.mark.usefixtures("fake_tmdb")
async def test_error_names_the_missing_release_date(tmp_path):
    with pytest.raises(RuntimeError, match=r"no release date.*--year"):
        await tmdb.set_tmdb_metadata(_meta(tmp_path), "Somewhere to Be")
