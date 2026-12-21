# ruff: noqa: S101

from __future__ import annotations

import asyncio

import pytest

from src import torrentsearch
from src.meta import Meta


@pytest.mark.parametrize(("audiobook", "searched"), [(False, False), (True, True)])
def test_ebooks_skip_the_tracker_search(monkeypatch, tmp_path, audiobook, searched):
    calls = []

    def selected(_config):
        calls.append(True)
        return []

    monkeypatch.setattr(torrentsearch, "_selected_tracker_names", selected)
    meta = Meta(
        base_dir=str(tmp_path),
        uuid="release",
        path=str(tmp_path / "book.epub"),
        filelist=[str(tmp_path / "book.epub")],
        category="BOOK",
        audiobook=audiobook,
    )

    result = asyncio.run(torrentsearch.find_torrent_on_trackers(meta, {}, None))

    assert result is None
    assert bool(calls) is searched
