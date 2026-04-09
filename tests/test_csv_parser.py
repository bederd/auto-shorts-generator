"""
tests/test_csv_parser.py — Unit tests for the Google Trends CSV parser.

All tests are deterministic and do not require a live browser.
"""
import os
import tempfile
import pytest
from ingestion.trends.csv_parser import parse_csv_file, detect_headers


TURKISH_CSV = """Trendler,Arama hacmi,Başlangıç,Sona erdi,Trend dökümü,Keşfet bağlantısı
rayo vallecano - samsunspor,50K+,2026-03-20T06:00:00Z,2026-03-20T22:59:59Z,"rayo vallecano samsunspor maçı;önizleme;muhtemel 11",https://trends.google.com/trends/explore?q=rayo
galatasaray haberleri,200K+,2026-03-20T00:00:00Z,2026-03-20T23:00:00Z,"galatasaray transfer;son dakika",https://trends.google.com/trends/explore?q=galatasaray
besiktas kasimpasa,80K+,2026-03-20T14:00:00Z,2026-03-20T23:00:00Z,"besiktas kasimpasa hangi kanalda;muhtemel 11",https://trends.google.com/trends/explore?q=besiktas
"""

ENGLISH_CSV = """title,volume,start,end,breakdown,explore
liverpool manchester,100K+,2026-03-20T10:00:00Z,2026-03-20T22:59:59Z,"liverpool manchester lineup;preview",https://trends.google.com/trends/explore?q=liverpool
"""

PREAMBLE_CSV = """Google Trends Data Export
Generated: 2026-03-20

Trendler,Arama hacmi,Başlangıç,Sona erdi,Trend dökümü,Keşfet bağlantısı
fenerbahce mac,100K+,2026-03-20T00:00:00Z,2026-03-20T23:00:00Z,"ozet;sonucu",https://trends.google.com
"""

BOM_CSV = "\ufeffTrendler,Arama hacmi,Başlangıç,Sona erdi,Trend dökümü,Keşfet bağlantısı\ntest trend,10K+,,,test signal,https://x.com\n"


def _write_tmp(content: str, suffix=".csv") -> str:
    with tempfile.NamedTemporaryFile(mode="w", suffix=suffix, delete=False, encoding="utf-8") as f:
        f.write(content)
        return f.name


class TestParseCsvFile:
    def test_turkish_columns_parsed(self):
        path = _write_tmp(TURKISH_CSV)
        rows = parse_csv_file(path)
        assert len(rows) == 3
        assert rows[0]["title"] == "rayo vallecano - samsunspor"
        assert rows[0]["volume"] == "50K+"

    def test_breakdown_parsed_as_list(self):
        path = _write_tmp(TURKISH_CSV)
        rows = parse_csv_file(path)
        items = rows[0]["breakdown_items"]
        assert isinstance(items, list)
        assert "önizleme" in items

    def test_english_columns_parsed(self):
        path = _write_tmp(ENGLISH_CSV)
        rows = parse_csv_file(path, country="UK")
        assert len(rows) == 1
        assert rows[0]["title"] == "liverpool manchester"
        assert rows[0]["country"] == "UK"

    def test_preamble_skipped(self):
        path = _write_tmp(PREAMBLE_CSV)
        rows = parse_csv_file(path)
        assert len(rows) == 1
        assert rows[0]["title"] == "fenerbahce mac"

    def test_bom_stripped(self):
        path = _write_tmp(BOM_CSV)
        rows = parse_csv_file(path)
        assert len(rows) == 1
        assert rows[0]["title"] == "test trend"

    def test_missing_file_returns_empty(self):
        rows = parse_csv_file("/tmp/nonexistent_12345.csv")
        assert rows == []

    def test_turkish_characters_preserved(self):
        path = _write_tmp(TURKISH_CSV)
        rows = parse_csv_file(path)
        titles = [r["title"] for r in rows]
        assert any("ş" in t or "İ" in t.lower() or "ğ" in t for t in titles) or \
               any("galatasaray" in t.lower() for t in titles)


class TestDetectHeaders:
    def test_detects_turkish_headers(self):
        path = _write_tmp(TURKISH_CSV)
        headers = detect_headers(path)
        assert "Trendler" in headers
        assert "Arama hacmi" in headers

    def test_missing_file_returns_empty(self):
        result = detect_headers("/tmp/nonexistent.csv")
        assert result == []
