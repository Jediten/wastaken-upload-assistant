from unittest.mock import AsyncMock

import pytest

from src import book_prep
from src.book_extractors import extract_audiobook_series_from_title, title_with_series
from src.book_prep import normalize_audiobook_title, strip_part_number, strip_track_title
from src.get_name import NameManager
from src.meta import Meta


def test_normalize_audiobook_title_removes_repeated_series_suffix():
    assert normalize_audiobook_title("Livro Exemplo: Série Imaginária", "Série Imaginária") == "Livro Exemplo"  # noqa: S101


def test_normalize_audiobook_title_keeps_title_equal_to_series():
    assert normalize_audiobook_title("Série Exemplo", "Série Exemplo") == "Série Exemplo"  # noqa: S101


def test_normalize_audiobook_title_keeps_title_without_series():
    assert normalize_audiobook_title("Livro Sem Série", "") == "Livro Sem Série"  # noqa: S101


def test_normalize_audiobook_title_removes_repeated_series_prefix():
    assert normalize_audiobook_title("Série Imaginária: Livro Exemplo", "Série Imaginária") == "Livro Exemplo"  # noqa: S101


def test_normalize_audiobook_title_removes_repeated_series_volume_suffix():
    assert (  # noqa: S101
        normalize_audiobook_title(
            "3. Tema Exemplo - Livro Inventado: Coleção Fictícia - Vol. 7",
            "Coleção Fictícia",
            "7",
        )
        == "3. Tema Exemplo - Livro Inventado"
    )


def test_normalize_audiobook_title_removes_matching_trailing_series_index():
    assert normalize_audiobook_title("Livro Inventado 2", "Coleção Fictícia", "2") == "Livro Inventado"  # noqa: S101


def test_normalize_audiobook_title_keeps_other_trailing_numbers():
    assert normalize_audiobook_title("Livro Inventado 12", "Coleção Fictícia", "2") == "Livro Inventado 12"  # noqa: S101
    assert normalize_audiobook_title("Livro Inventado 2", "Coleção Fictícia", "3") == "Livro Inventado 2"  # noqa: S101


def test_normalize_audiobook_title_keeps_title_without_index():
    assert normalize_audiobook_title("Livro Inventado 2", "Coleção Fictícia") == "Livro Inventado 2"  # noqa: S101


def test_extract_audiobook_series_without_comma():
    assert extract_audiobook_series_from_title("Livro Exemplo: Série Imaginária Livro 2") == ("Livro Exemplo", "Série Imaginária", "2")  # noqa: S101


def test_extract_audiobook_history_series_format():
    assert extract_audiobook_series_from_title("Capítulo Exemplo: História 4 de Série Imaginária") == (  # noqa: S101
        "Capítulo Exemplo",
        "Série Imaginária",
        "4",
    )


def test_extract_audiobook_series_keeps_regular_subtitle():
    assert extract_audiobook_series_from_title("Livro Exemplo: Uma investigação fictícia") == ("Livro Exemplo: Uma investigação fictícia", "", "")  # noqa: S101


def test_normalize_audiobook_title_removes_parenthesised_series_suffix():
    assert normalize_audiobook_title("Sunrise on the Reaping (The Hunger Games)", "The Hunger Games") == "Sunrise on the Reaping"  # noqa: S101
    assert normalize_audiobook_title("Catching Fire (Hunger Games, Book 2)", "Hunger Games") == "Catching Fire"  # noqa: S101
    assert normalize_audiobook_title("Mockingjay [The Hunger Games #3]", "The Hunger Games", "3") == "Mockingjay"  # noqa: S101
    assert normalize_audiobook_title("(The Hunger Games)", "The Hunger Games") == "(The Hunger Games)"  # noqa: S101


def test_normalize_audiobook_title_keeps_titles_that_only_share_words_with_the_series():
    assert normalize_audiobook_title("The Housemaid's Secret", "The Housemaid", "2") == "The Housemaid's Secret"  # noqa: S101
    assert normalize_audiobook_title("Dune Messiah", "Dune", "2") == "Dune Messiah"  # noqa: S101
    assert normalize_audiobook_title("Children of Dune", "Dune", "3") == "Children of Dune"  # noqa: S101


def test_normalize_audiobook_title_removes_series_set_apart_by_a_dash():
    assert normalize_audiobook_title("The Housemaid - The Housemaid's Secret", "The Housemaid") == "The Housemaid's Secret"  # noqa: S101
    assert normalize_audiobook_title("Livro Exemplo – Série Imaginária", "Série Imaginária") == "Livro Exemplo"  # noqa: S101, RUF001


@pytest.mark.parametrize(
    "subtitle",
    [
        "A LitRPG Progression Fantasy",
        "A GameLit Adventure",
        "An Epic Progression Fantasy",
        "A Novel",
        "A Novella",
        "A Space Opera Novel",
        "A Novel of the Invented War",
        "Book 1",
        "Volume One",
    ],
)
def test_normalize_audiobook_title_keeps_the_series_name_before_a_generic_subtitle(subtitle):
    assert normalize_audiobook_title(f"Imaginary System: {subtitle}", "Imaginary System", "1") == "Imaginary System"  # noqa: S101


@pytest.mark.parametrize("book", ["The Sample Stone", "A Novel Approach", "A Christmas Adventure", "The Book of Examples", "Part of the Plan"])
def test_normalize_audiobook_title_still_drops_the_series_before_a_real_title(book):
    assert normalize_audiobook_title(f"Imaginary System: {book}", "Imaginary System", "1") == book  # noqa: S101


def test_strip_part_number_drops_the_number_of_a_split_book():
    files = ["/b/Example_ Sample [Unabridged] 1.m4b", "/b/Example_ Sample [Unabridged] 2.m4b"]
    assert strip_part_number("Sample 2", files[1], files) == "Sample"  # noqa: S101
    assert strip_part_number("Sample, Part 2", files[1], files) == "Sample"  # noqa: S101
    assert strip_part_number("Sample", files[1], files) == "Sample"  # noqa: S101


def test_strip_part_number_keeps_numbers_that_belong_to_the_title():
    parts = ["/b/Fahrenheit 451 1.m4b", "/b/Fahrenheit 451 2.m4b"]
    assert strip_part_number("Fahrenheit 451", parts[1], parts) == "Fahrenheit 451"  # noqa: S101
    # A single file, unlike names, and numbers that do not run from 1 are not split books
    assert strip_part_number("Sample 2", "/b/Sample 2.m4b", ["/b/Sample 2.m4b"]) == "Sample 2"  # noqa: S101
    assert strip_part_number("Sample 2", "/b/Sample 2.m4b", ["/b/Other 1.m4b", "/b/Sample 2.m4b"]) == "Sample 2"  # noqa: S101
    assert strip_part_number("Sample 3", "/b/Sample 3.m4b", ["/b/Sample 2.m4b", "/b/Sample 3.m4b"]) == "Sample 3"  # noqa: S101
    assert strip_part_number("Chapter 2", parts[1], parts) == "Chapter 2"  # noqa: S101
    assert strip_part_number("2", "/b/02.mp3", ["/b/01.mp3", "/b/02.mp3"]) == "2"  # noqa: S101


def test_strip_track_title_reduces_a_track_to_its_book():
    files = ["/b/Sample Book - 001 - Opening.mp3", "/b/Sample Book - 018 - The next morning....mp3"]
    assert strip_track_title("Sample Book - 018 - The next morning..", files) == "Sample Book"  # noqa: S101
    assert strip_track_title("Sample Book", files) == "Sample Book"  # noqa: S101


def test_strip_track_title_keeps_other_titles():
    title = "Sample Book - 18 - A Subtitle"
    assert strip_track_title(title, ["/b/Sample Book - 18 - A Subtitle.m4b"]) == title  # noqa: S101
    assert strip_track_title(title, ["/b/Sample Book - 18 - A Subtitle.mp3", "/b/Other.mp3"]) == title  # noqa: S101
    assert strip_track_title(title, []) == title  # noqa: S101


def test_title_with_series_does_not_repeat_the_series():
    assert title_with_series("Sample Book", "Imaginary System") == "Imaginary System: Sample Book"  # noqa: S101
    assert title_with_series("Imaginary System", "Imaginary System") == "Imaginary System"  # noqa: S101
    assert title_with_series("Imaginary System: A Novel", "Imaginary System") == "Imaginary System: A Novel"  # noqa: S101
    assert title_with_series("Dune Messiah", "Dune") == "Dune: Dune Messiah"  # noqa: S101
    assert title_with_series("Sample Book", "") == "Sample Book"  # noqa: S101


def _audiobook(**values):
    return Meta(category="BOOK", audiobook=True, author="Mira Example", book_series="Imaginary System", book_series_index="1", edition="Unabridged", year=2023, **values)


def test_base_name_does_not_repeat_the_series():
    def name(title):
        return " ".join(NameManager({}).extract_book_name(_audiobook(title=title)).split())

    assert name("Imaginary System") == "Mira Example - Imaginary System 1 Unabridged 2023 AUDIOBOOK"  # noqa: S101
    assert name("Sample Book") == "Mira Example - Imaginary System: Sample Book 1 Unabridged 2023 AUDIOBOOK"  # noqa: S101


@pytest.mark.asyncio
async def test_a_title_set_by_hand_is_kept_as_given(tmp_path, monkeypatch):
    monkeypatch.setattr(book_prep, "get_audiobook_duration", AsyncMock(return_value=(60.0, "00h 01m 00s")))
    monkeypatch.setattr(book_prep, "get_audiobook_bitrate", AsyncMock(return_value=None))
    monkeypatch.setattr(book_prep, "export_info", AsyncMock(return_value={"media": {"track": [{"@type": "General"}]}}))
    monkeypatch.setattr(
        book_prep,
        "fetch_audible_metadata",
        AsyncMock(return_value={"title": "Imaginary System: A LitRPG", "book_series": "Imaginary System", "book_series_index": "1"}),
    )
    title = "Imaginary System: A LitRPG"
    meta = Meta(audiobook=True, title=title, book_title=title, asin="B0SRCH1234", book_asin="B0SRCH1234", author="Mira Example", edit=False)

    await book_prep.gather_book_prep(meta, str(tmp_path / "book.m4b"), str(tmp_path), {"DEFAULT": {"google_books_api_key": "test"}})

    assert meta.title == title  # noqa: S101
