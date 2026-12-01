"""Rows of one sheet of an Excel workbook, read as text without loading the whole sheet.

A workbook is a zip of XML parts. Cells hold a number, a shared string or an inline string.
The XML is read with defusedxml, which refuses a document type or entity. A workbook whose
parts are missing or do not parse raises LayoutChanged, so the run stops and a person looks.
"""

from __future__ import annotations

import io
import posixpath
import re
import zipfile
from collections.abc import Iterator
from xml.etree.ElementTree import ParseError

from defusedxml.common import DefusedXmlException
from defusedxml.ElementTree import iterparse, parse

from collectors.base import LayoutChanged

_NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
_REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
_CELL = re.compile(r"([A-Z]+)(\d+)")


def _column(ref: str) -> int:
    letters = _CELL.match(ref or "")
    if not letters:
        raise LayoutChanged(f"a cell has no usable reference: {ref!r}")
    n = 0
    for ch in letters.group(1):
        n = n * 26 + ord(ch) - 64
    return n - 1


def _text(node) -> str:
    return "".join(t.text or "" for t in node.iter(_NS + "t"))


def _sheet_part(archive: zipfile.ZipFile, name: str) -> str:
    book = parse(archive.open("xl/workbook.xml"), forbid_dtd=True).getroot()
    rid = None
    for sheet in book.iter(_NS + "sheet"):
        if sheet.get("name") == name:
            rid = sheet.get(_REL)
    if rid is None:
        raise LayoutChanged(f"the workbook has no sheet named {name!r}")
    rels = parse(archive.open("xl/_rels/workbook.xml.rels"), forbid_dtd=True).getroot()
    for rel in rels:
        if rel.get("Id") == rid:
            target = rel.get("Target", "")
            return target.lstrip("/") if target.startswith("/") else posixpath.join("xl", target)
    raise LayoutChanged(f"sheet {name!r} points to no part")


def sheet_names(body: bytes) -> list[str]:
    """The workbook's sheet names, in order."""
    try:
        archive = zipfile.ZipFile(io.BytesIO(body))
        book = parse(archive.open("xl/workbook.xml"), forbid_dtd=True).getroot()
    except (zipfile.BadZipFile, KeyError, ParseError, DefusedXmlException) as exc:
        raise LayoutChanged(f"the workbook could not be read: {exc}") from exc
    return [s.get("name", "") for s in book.iter(_NS + "sheet")]


def sheet_rows(body: bytes, name: str) -> Iterator[list[str]]:
    """Each row of the named sheet as a list of cell text, with "" for an empty cell."""
    try:
        archive = zipfile.ZipFile(io.BytesIO(body))
        shared: list[str] = []
        if "xl/sharedStrings.xml" in archive.namelist():
            for _event, node in iterparse(archive.open("xl/sharedStrings.xml"), forbid_dtd=True):
                if node.tag == _NS + "si":
                    shared.append(_text(node))
                    node.clear()
        part = _sheet_part(archive, name)
        for _event, node in iterparse(archive.open(part), forbid_dtd=True):
            if node.tag != _NS + "row":
                continue
            row: list[str] = []
            for cell in node.iter(_NS + "c"):
                at = _column(cell.get("r", ""))
                kind = cell.get("t")
                value = cell.find(_NS + "v")
                if kind == "s" and value is not None:
                    text = shared[int(value.text or "0")]
                elif kind == "inlineStr":
                    text = _text(cell)
                else:
                    text = (value.text or "") if value is not None else ""
                row.extend([""] * (at - len(row)))
                row.append(text.strip())
            node.clear()
            yield row
    except (zipfile.BadZipFile, KeyError, ParseError, DefusedXmlException, IndexError) as exc:
        raise LayoutChanged(f"the workbook could not be read: {exc}") from exc


def make_workbook(sheets: dict[str, list[list[str]]]) -> bytes:
    """A small workbook of inline strings, for test fixtures cut from a real file."""

    def esc(s: str) -> str:
        return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

    def col(i: int) -> str:
        out = ""
        i += 1
        while i:
            i, r = divmod(i - 1, 26)
            out = chr(65 + r) + out
        return out

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        names = list(sheets)
        z.writestr(
            "xl/workbook.xml",
            '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
            "<sheets>"
            + "".join(
                f'<sheet name="{esc(n)}" sheetId="{i + 1}" r:id="rId{i + 1}"/>'
                for i, n in enumerate(names)
            )
            + "</sheets></workbook>",
        )
        z.writestr(
            "xl/_rels/workbook.xml.rels",
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            + "".join(
                f'<Relationship Id="rId{i + 1}" Target="worksheets/sheet{i + 1}.xml"/>'
                for i in range(len(names))
            )
            + "</Relationships>",
        )
        for i, n in enumerate(names):
            rows = "".join(
                f'<row r="{r + 1}">'
                + "".join(
                    f'<c r="{col(c)}{r + 1}" t="inlineStr"><is><t>{esc(v)}</t></is></c>'
                    for c, v in enumerate(cells)
                    if v != ""
                )
                + "</row>"
                for r, cells in enumerate(sheets[n])
            )
            z.writestr(
                f"xl/worksheets/sheet{i + 1}.xml",
                '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
                f"<sheetData>{rows}</sheetData></worksheet>",
            )
    return buf.getvalue()
