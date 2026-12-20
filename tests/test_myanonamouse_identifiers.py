# ruff: noqa: S101
from unittest.mock import AsyncMock

import pytest

from src import book_prep
from src.meta import Meta
from src.myanonamouse import myanonamouse_manager


@pytest.mark.parametrize(
    ("item", "expected"),
    [
        ({"isbn": "ASIN:B0FJ4ZZW9H"}, {"asin": "B0FJ4ZZW9H"}),
        ({"isbn": "asin: b0fj4zzw9h"}, {"asin": "B0FJ4ZZW9H"}),
        ({"isbn": "B0FJ4ZZW9H"}, {"asin": "B0FJ4ZZW9H"}),
        ({"isbn": "ASIN:B0FJ4ZZW9H", "asin": "B0OTHER123"}, {"asin": "B0OTHER123"}),
        ({"isbn": "978-1-5387-6967-6"}, {"isbn": "9781538769676"}),
        ({"isbn": "ISBN 0-12-345647-x"}, {"isbn": "012345647X"}),
        ({"isbn": "unknown"}, {}),
    ],
)
def test_mam_isbn_field_holding_an_asin_becomes_the_asin(item, expected):
    metadata = myanonamouse_manager._parse_torrent_info(item)

    assert {key: metadata[key] for key in ("isbn", "asin") if key in metadata} == expected


def _book_prep_mocks(monkeypatch, mam_data, chosen):
    monkeypatch.setattr(myanonamouse_manager, "search_by_id", AsyncMock(return_value=mam_data))
    find = AsyncMock(return_value=chosen)
    monkeypatch.setattr(book_prep, "find_book_identifier", find)
    from src.google_books import google_books_manager
    from src.openlibrary import openlibrary_manager

    monkeypatch.setattr(google_books_manager, "search_by_isbn", AsyncMock(return_value=None))
    monkeypatch.setattr(openlibrary_manager, "search_by_isbn", AsyncMock(return_value=None))
    return find


@pytest.mark.asyncio
async def test_mam_match_without_an_identifier_still_searches_the_catalogs(tmp_path, monkeypatch):
    find = _book_prep_mocks(monkeypatch, {"title": "Reel", "author": "Kennedy Ryan"}, {"source": "openlibrary", "isbn": "9781538721094"})
    meta = Meta(filelist=[], torrent_comments=[{"trackers": "myanonamouse.net", "comment": "MID=123"}])

    await book_prep.gather_book_prep(meta, "fictional.epub", str(tmp_path), {"DEFAULT": {"mam_api_key": "test"}})

    find.assert_awaited_once()
    assert meta.isbn == "9781538721094"


@pytest.mark.parametrize("mam_data", [{"title": "Score", "isbn": "9781538769676"}, {"title": "Anatomy of an Alibi", "asin": "B0FJ4ZZW9H"}])
@pytest.mark.asyncio
async def test_mam_match_with_an_identifier_skips_the_catalog_search(tmp_path, monkeypatch, mam_data):
    find = _book_prep_mocks(monkeypatch, mam_data, None)
    meta = Meta(filelist=[], torrent_comments=[{"trackers": "myanonamouse.net", "comment": "MID=123"}])

    await book_prep.gather_book_prep(meta, "fictional.epub", str(tmp_path), {"DEFAULT": {"mam_api_key": "test"}})

    find.assert_not_awaited()
