# ruff: noqa: S101
from unittest.mock import AsyncMock, MagicMock

import pytest

from src.meta import Meta
from src.metadata_searching import get_tv_data

pytestmark = pytest.mark.asyncio


def _meta(**kwargs) -> Meta:
    return Meta(
        category="TV",
        tmdb_id=256560,
        tvdb_id=0,
        tvmaze_id=0,
        season_int=2,
        episode_int=1,
        tv_pack=False,
        not_anime=True,
        **kwargs,
    )


async def test_tmdb_episode_title_used_when_tvdb_and_tvmaze_have_none():
    tmdb_manager = MagicMock()
    tmdb_manager.get_episode_details = AsyncMock(return_value={"name": "Numbers", "overview": "Moses initiates family bonding."})

    meta = await get_tv_data(_meta(), MagicMock(), tmdb_manager)

    assert meta.auto_episode_title == "Numbers"
    assert meta.overview_meta == "Moses initiates family bonding."
    tmdb_manager.get_episode_details.assert_awaited_once_with(256560, 2, 1)


async def test_tmdb_placeholder_episode_name_is_ignored():
    tmdb_manager = MagicMock()
    tmdb_manager.get_episode_details = AsyncMock(return_value={"name": "Episode 1", "overview": ""})

    meta = await get_tv_data(_meta(), MagicMock(), tmdb_manager)

    assert meta.auto_episode_title is None
