# Upload Assistant © 2025 Audionut & wastaken7 — Licensed under UAPL v1.0
from typing import Any

from src.console import logger
from src.meta import Meta
from src.trackers.UNIT3D import UNIT3D
from src.trackers.UNIT3D.infinityhd import InfinityHD

Config = dict[str, Any]

# Groups banned only for some release types, keyed by the lowercase tag.
TYPE_SCOPED_BANS: dict[str, tuple[str, frozenset[str]]] = {
    "evo": ("EVO", frozenset({"DISC", "REMUX", "ENCODE", "WEBRIP", "HDTV"})),
    "mt": ("MT", frozenset({"REMUX", "ENCODE", "WEBDL", "WEBRIP", "HDTV"})),
    "mteam": ("MTeam", frozenset({"REMUX", "ENCODE", "WEBDL", "WEBRIP", "HDTV"})),
    "terminal": ("TERMiNAL", frozenset({"ENCODE", "WEBRIP"})),
    "vision": ("ViSION", frozenset({"ENCODE", "WEBRIP"})),
}


class ThorHub(InfinityHD):
    """
    Thor HUB is a private tracker for movies, TV and music.

    Its upload rules and naming guide are InfinityHD's, so it names and checks uploads the same way.
    Its category, type and resolution IDs are stock UNIT3D, with no anime categories: anime goes under Movies or TV.
    """

    tracker = "THORHUB"
    display_name = "Thor HUB"
    base_url = "https://thorhub.eu"
    # From the site's banned groups wiki. Type-scoped bans are in TYPE_SCOPED_BANS.
    banned_groups = (
        "24xHD",
        "3LTON",
        "41RGB",
        "4K4U",
        "4yEo",
        "ADE",
        "AFG",
        "afm72",
        "AniHLS",
        "AnimeRG",
        "AniURL",
        "AOC",
        "AROMA",
        "aXXo",
        "AZAZE",
        "BARC0DE",
        "BAUCKLEY",
        "BdC",
        "beAst",
        "BHDStudio",
        "BONE",
        "BRiNK",
        "Brrip",
        "BTM",
        "C1NEM4",
        "C4K",
        "CDDHD",
        "Celdra",
        "CHAOS",
        "CHD",
        "CHX",
        "CiNE",
        "CM8",
        "COLLECTiVE",
        "CREATiVE24",
        "CrEwSaDe",
        "CrYpToR",
        "CTFOH",
        "d3g",
        "DDR",
        "DeadFish",
        "DepraveD",
        "DNL",
        "DRX",
        "ELiTE",
        "EPiC",
        "EuReKA",
        "FaNGDiNG0",
        "Feranki1980",
        "FGT",
        "Flights",
        "FMD",
        "FRDS",
        "FreetheFish",
        "FUM",
        "FZHD",
        "GalaxyRG",
        "GalaxyTV",
        "Garshasp",
        "GHD",
        "GHOSTS",
        "GPTHD",
        "HAiKU",
        "HD2DVD",
        "HDHUB4U",
        "HDS",
        "HDT",
        "HDTime",
        "HDWinG",
        "Hi10",
        "HiQVE",
        "iNTENSO",
        "ION10",
        "iPlanet",
        "iVy",
        "jennaortegaUHD",
        "JFF",
        "JIVE",
        "Joy",
        "KC",
        "KiNGDOM",
        "KIRA",
        "L0SERNIGHT",
        "LAMA",
        "Leffe",
        "LEGi0N",
        "Liber8",
        "LiGaS",
        "LOAD",
        "LUCY",
        "MarkII",
        "MeGusta",
        "Mesc",
        "mHD",
        "mSD",
        "MySiLU",
        "NaNi",
        "nHD",
        "NhaNc3",
        "nikt0",
        "nSD",
        "OFT",
        "Pahe",
        "PATOMiEL",
        "PiRaTeS",
        "PlaySD",
        "PRODJi",
        "PSA",
        "PTNK",
        "QxR",
        "r00t",
        "RAPiDCOWS",
        "RARBG",
        "RARTV",
        "RDN",
        "REsuRRecTioN",
        "RetroPeeps",
        "RMTeam",
        "RU4HD",
        "SANTi",
        "SARTRE",
        "SasukeducK",
        "SHD",
        "ShieldBearer",
        "Silence",
        "SPASM",
        "SPDVD",
        "STUTTERSHIT",
        "SUNSCREEN",
        "TBS",
        "TEKNO3D",
        "Telly",
        "TG",
        "TGx",
        "Tigole",
        "TIKO",
        "TM",
        "TORRENTGALAXY",
        "UPiNSMOKE",
        "URANiME",
        "VIDEOHOLE",
        "VISIONPLUSHDR",
        "VISIONPLUSHDR-X",
        "VISIONPLUSHDR1000",
        "VXT",
        "WAF",
        "WiKi",
        "WKS",
        "WORLD",
        "x0r",
        "XLF",
        "xRed",
        "XS",
        "YIFY",
        "YTS",
        "YTS.MX",
        "Zero00",
        "Zeus",
        "ZKBL",
        "ZmN",
        "ZMNT",
    )
    banned_url = ""
    id_url = f"{base_url}/api/torrents/"
    upload_url = f"{base_url}/api/torrents/upload"
    search_url = f"{base_url}/api/torrents/filter"
    requests_url = f"{base_url}/api/requests/filter"
    torrent_url = f"{base_url}/torrents/"
    tracker_urls = ("https://thorhub.eu",)

    def __init__(self, config: Config) -> None:
        UNIT3D.__init__(self, config, tracker_name="THORHUB")

    async def get_category_id(self, meta: Meta, category: str | None = None, reverse: bool = False, mapping_only: bool = False) -> dict[str, str]:
        return await UNIT3D.get_category_id(self, meta, category or "", reverse, mapping_only)

    async def get_resolution_id(self, meta: Meta, resolution: str | None = None, reverse: bool = False, mapping_only: bool = False) -> dict[str, str]:
        return await UNIT3D.get_resolution_id(self, meta, resolution or "", reverse, mapping_only)

    async def get_additional_checks(self, meta: Meta) -> bool:
        group = str(meta.tag or "").lstrip("-").strip().casefold()
        scoped = TYPE_SCOPED_BANS.get(group)
        if scoped and meta.type in scoped[1]:
            logger.info(f"{self.tracker}: [bold red]does not allow {scoped[0]} releases of this type. Skipping upload.")
            return False
        return await super().get_additional_checks(meta)
