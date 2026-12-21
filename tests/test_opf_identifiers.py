# ruff: noqa: S101
import xml.etree.ElementTree as ET
import zipfile

import pytest

from src.book_extractors import extract_epub_metadata, opf_identifiers

OPF_NS = 'xmlns="http://www.idpf.org/2007/opf" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:opf="http://www.idpf.org/2007/opf"'


def _opf(identifiers: str, extra: str = "") -> str:
    return f'<?xml version="1.0" encoding="utf-8"?><package {OPF_NS} version="2.0"><metadata>{identifiers}{extra}</metadata></package>'


@pytest.mark.parametrize(
    ("identifiers", "expected"),
    [
        (
            '<dc:identifier opf:scheme="MOBI-ASIN">B0ABCDE123</dc:identifier>'
            '<dc:identifier id="uuid_id" opf:scheme="uuid">1a2b3c4d-5e6f-7a8b-9c0d-aeafbacbdcfe</dc:identifier>'
            '<dc:identifier opf:scheme="calibre">1a2b3c4d-5e6f-7a8b-9c0d-aeafbacbdcfe</dc:identifier>',
            ("", "B0ABCDE123"),
        ),
        ('<dc:identifier opf:scheme="AMAZON">b0abcde123</dc:identifier>', ("", "B0ABCDE123")),
        ("<dc:identifier>amazon:B0ABCDE123</dc:identifier>", ("", "B0ABCDE123")),
        ("<dc:identifier>B0ABCDE123</dc:identifier>", ("", "B0ABCDE123")),
        ("<dc:identifier>urn:isbn:978-0-306-40615-7</dc:identifier>", ("9780306406157", "")),
        ('<dc:identifier opf:scheme="ISBN">9780306406157</dc:identifier>', ("9780306406157", "")),
        ('<dc:identifier opf:scheme="ISBN">0-8044-2957-X</dc:identifier>', ("080442957X", "")),
        ("<dc:identifier>9780306406157</dc:identifier>", ("9780306406157", "")),
        (
            '<dc:identifier opf:scheme="ISBN">9780306406157</dc:identifier><dc:identifier opf:scheme="MOBI-ASIN">B0ABCDE123</dc:identifier>',
            ("9780306406157", "B0ABCDE123"),
        ),
        (
            '<dc:identifier>9780306406157</dc:identifier><dc:identifier opf:scheme="ISBN">080442957X</dc:identifier>',
            ("080442957X", ""),
        ),
        ("<dc:identifier>1a2b3c4d-5e6f-7a8b-9c0d-aeafbacbdcfe</dc:identifier>", ("", "")),
        ("<dc:identifier>urn:uuid:1a2b3c4d-5e6f-7a8b-9c0d-aeafbacbdcfe</dc:identifier>", ("", "")),
        ("<dc:identifier>1234567891</dc:identifier>", ("", "")),
    ],
)
def test_opf_identifiers_reads_the_isbn_and_asin_by_scheme(identifiers, expected):
    assert opf_identifiers(ET.fromstring(_opf(identifiers))) == expected


def test_epub_from_a_kindle_conversion_yields_its_asin(tmp_path):
    epub = tmp_path / "The Glass Orchard - Mira Fenwick.epub"
    opf = _opf(
        '<dc:identifier opf:scheme="MOBI-ASIN">B0ABCDE123</dc:identifier><dc:identifier id="uuid_id" opf:scheme="uuid">1a2b3c4d-5e6f-7a8b-9c0d-aeafbacbdcfe</dc:identifier>',
        "<dc:title>The Glass Orchard</dc:title>"
        '<dc:creator opf:role="aut">Mira Fenwick</dc:creator>'
        "<dc:publisher>Lanternfall Press</dc:publisher>"
        "<dc:date>2021-03-04T00:00:00+00:00</dc:date>",
    )
    container = (
        '<?xml version="1.0"?><container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">'
        '<rootfiles><rootfile full-path="content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>'
    )
    with zipfile.ZipFile(epub, "w") as z:
        z.writestr("mimetype", "application/epub+zip")
        z.writestr("META-INF/container.xml", container)
        z.writestr("content.opf", opf)

    metadata = extract_epub_metadata(str(epub))

    assert metadata["asin"] == "B0ABCDE123"
    assert "isbn" not in metadata
    assert metadata["title"] == "The Glass Orchard"
    assert metadata["publisher"] == "Lanternfall Press"
    assert metadata["year"] == "2021"
