import asyncio
from pathlib import Path

from src.meta import Meta
from src.trackers.UNIT3D.lastdigitalunderground import LastDigitalUnderground

JPEG = b"\xff\xd8\xff\xe0" + b"\x00" * 64


def _tracker() -> LastDigitalUnderground:
    return LastDigitalUnderground({"DEFAULT": {}, "TRACKERS": {"LASTDIGITALUNDERGROUND": {}}})


def test_ldu_ebook_sends_isbn():
    meta = Meta(category="BOOK", isbn="978-0-307-74365-7", asin="B00ABCDEFG")

    assert asyncio.run(_tracker().get_additional_data(meta)) == {"isbn": "9780307743657"}


def test_ldu_ebook_skips_malformed_isbn():
    meta = Meta(category="BOOK", isbn="12345")

    assert asyncio.run(_tracker().get_additional_data(meta)) == {}


def test_ldu_audiobook_sends_asin():
    meta = Meta(category="BOOK", audiobook=True, asin="b00abcdefg", isbn="9780307743657")

    assert asyncio.run(_tracker().get_additional_data(meta)) == {"asin": "B00ABCDEFG"}


def test_ldu_audiobook_skips_asin_that_is_not_audible():
    meta = Meta(category="BOOK", audiobook=True, asin="0307743659")

    assert asyncio.run(_tracker().get_additional_data(meta)) == {}


def test_ldu_xxx_goes_to_nsfw_with_tpdb_id():
    meta = Meta(category="XXX", name="Studio 26 12 04 Example XXX 1080p", keywords=["porn"], tpdb_id="scenes/example-scene-1")
    tracker = _tracker()

    assert asyncio.run(tracker.get_category_id(meta)) == {"category_id": "30"}
    assert asyncio.run(tracker.get_name(meta)) == {"name": "Studio 26 12 04 Example XXX 1080p"}
    assert asyncio.run(tracker.get_additional_data(meta)) == {"tpdb": "example-scene-1"}


def test_ldu_sends_poster_as_cover(tmp_path: Path, monkeypatch):
    monkeypatch.setattr("src.trackers.UNIT3D.is_valid_image_bytes", lambda _data: True)
    poster = tmp_path / "POSTER.jpg"
    poster.write_bytes(JPEG)
    meta = Meta(category="BOOK", base_dir=str(tmp_path), uuid="x", artwork_path=str(poster), artwork_banner_path=str(poster))

    files = asyncio.run(_tracker().get_additional_files(meta))

    assert list(files) == ["cover"]
    assert files["cover"] == ("POSTER.jpg", JPEG, "image/jpeg")


def test_ldu_leaves_out_oversized_cover(tmp_path: Path, monkeypatch):
    monkeypatch.setattr("src.trackers.UNIT3D.is_valid_image_bytes", lambda _data: True)
    poster = tmp_path / "POSTER.jpg"
    poster.write_bytes(JPEG)
    tracker = _tracker()
    tracker.cover_max_size = 8

    assert asyncio.run(tracker.get_additional_files(Meta(category="BOOK", base_dir=str(tmp_path), uuid="x", artwork_path=str(poster)))) == {}
