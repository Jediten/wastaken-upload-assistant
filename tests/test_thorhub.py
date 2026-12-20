"""Tests for the Thor HUB tracker."""

import asyncio
from unittest.mock import AsyncMock

import pytest

from src.meta import Meta
from src.trackers.UNIT3D.infinityhd import InfinityHD
from src.trackers.UNIT3D.thorhub import TYPE_SCOPED_BANS, ThorHub
from src.trackersetup import STATIC_AUTH_TYPES, TrackerSetup, api_trackers, tracker_class_map
from src.unit3d_catalogs import distributor_id

CONFIG = {
    "DEFAULT": {"tmdb_api": "test-key"},
    "TRACKERS": {"THORHUB": {"api_key": "thor-key"}, "INFINITYHD": {"api_key": "ihd-key"}},
}


def test_thorhub_is_registered_as_a_unit3d_api_tracker():
    assert tracker_class_map["THORHUB"] is ThorHub
    assert STATIC_AUTH_TYPES["THORHUB"] == "unit3d_api"
    assert "THORHUB" in api_trackers


def test_thorhub_reads_its_own_config_and_urls():
    tracker = ThorHub(CONFIG)

    assert tracker.tracker == "THORHUB"
    assert tracker.api_key == "thor-key"
    assert tracker.upload_url == "https://thorhub.eu/api/torrents/upload"
    assert tracker.search_url == "https://thorhub.eu/api/torrents/filter"
    assert tracker.torrent_url == "https://thorhub.eu/torrents/"
    assert tracker.banned_url == ""


@pytest.mark.parametrize(
    ("category", "anime", "expected"),
    [("MOVIE", False, "1"), ("TV", False, "2"), ("MOVIE", True, "1"), ("TV", True, "2")],
)
def test_anime_goes_under_movies_or_tv(category, anime, expected):
    tracker = ThorHub(CONFIG)
    meta = Meta(category=category, anime=anime)

    assert asyncio.run(tracker.get_category_id(meta)) == {"category_id": expected}


@pytest.mark.parametrize(
    ("type_", "expected"),
    [("DISC", "1"), ("REMUX", "2"), ("ENCODE", "3"), ("WEBDL", "4"), ("WEBRIP", "5"), ("HDTV", "6")],
)
def test_type_ids_are_stock(type_, expected):
    tracker = ThorHub(CONFIG)

    assert asyncio.run(tracker.get_type_id(Meta(type=type_))) == {"type_id": expected}


@pytest.mark.parametrize(
    ("resolution", "expected"),
    [("4320p", "1"), ("2160p", "2"), ("1080p", "3"), ("1080i", "4"), ("720p", "5")],
)
def test_resolution_ids_are_stock(resolution, expected):
    tracker = ThorHub(CONFIG)

    assert asyncio.run(tracker.get_resolution_id(Meta(resolution=resolution))) == {"resolution_id": expected}


@pytest.mark.parametrize(
    ("audio_languages", "expected"),
    [
        (["English"], "Clinic AKA Doctor Clinic S01 1080p WEB-DL"),
        (["Japanese"], "Clinic AKA Doctor Clinic S01 JAPANESE 1080p WEB-DL"),
    ],
)
def test_names_follow_the_infinityhd_guide(audio_languages, expected):
    names = []
    for tracker_cls in (ThorHub, InfinityHD):
        meta = Meta(
            category="TV",
            title="Clinic",
            year=2004,
            season="S01",
            resolution="1080p",
            name="Clinic S01 1080p WEB-DL",
            original_language="en",
            imdb_info={"title": "Doctor Clinic", "aka": "Clinic M.D."},
            language_checked=True,
            audio_languages=audio_languages,
        )
        tracker = tracker_cls(CONFIG)
        tracker._tmdb_en_title = AsyncMock(return_value="Clinic")
        tracker._tv_title_needs_year = AsyncMock(return_value=False)
        names.append(asyncio.run(tracker.get_name(meta))["name"])

    assert names == [expected, expected]


def test_uploads_below_1080_are_refused():
    tracker = ThorHub(CONFIG)

    assert asyncio.run(tracker.get_additional_checks(Meta(resolution="720p"))) is False


def test_banned_list_matches_the_wiki():
    plain = {group.casefold() for group in ThorHub.banned_groups}

    assert len(ThorHub.banned_groups) == len(plain) == 161
    assert len(TYPE_SCOPED_BANS) == 5
    assert not plain & set(TYPE_SCOPED_BANS)


@pytest.mark.parametrize(("tag", "expected"), [("-QxR", True), ("-yts.mx", True), ("-EVO", False), ("-FLUX", False)])
def test_banned_groups_are_found(tag, expected):
    meta = Meta(tag=tag, unattended=True)
    setup = TrackerSetup(CONFIG)

    assert asyncio.run(setup.check_banned_group("THORHUB", list(ThorHub.banned_groups), meta)) is expected


@pytest.mark.parametrize(
    ("tag", "type_", "allowed"),
    [
        ("-EVO", "WEBDL", True),
        ("-EVO", "REMUX", False),
        ("-MTeam", "DISC", True),
        ("-MT", "WEBDL", False),
        ("-TERMiNAL", "WEBDL", True),
        ("-ViSION", "ENCODE", False),
        ("-ViSION", "REMUX", True),
    ],
)
def test_type_scoped_bans(monkeypatch, tag, type_, allowed):
    monkeypatch.setattr(InfinityHD, "get_additional_checks", AsyncMock(return_value=True))
    tracker = ThorHub(CONFIG)

    assert asyncio.run(tracker.get_additional_checks(Meta(tag=tag, type=type_))) is allowed


def test_catalog_adds_the_site_distributors():
    assert distributor_id("Thor HUB", "thorhub") == "966"
    assert distributor_id("FREYJAS", "thorhub") == "967"
    assert distributor_id("Criterion", "thorhub") == distributor_id("Criterion")
