"""A small reader for Mapbox Vector Tiles, the format map tiles of lines and shapes come in.

Only what the radar needs: each layer's features with their fields and their geometry in the
tile's own grid. The format is public: https://github.com/mapbox/vector-tile-spec, version 2.
A tile is a protocol buffer, so the reader walks its fields by hand and needs no library.

A tile that cannot be read raises LayoutChanged. It is never guessed at.
"""

from __future__ import annotations

import struct
from dataclasses import dataclass, field

from collectors.base import LayoutChanged

POINT, LINE, POLYGON = 1, 2, 3
_MOVE, _LINE, _CLOSE = 1, 2, 7

Path = list[tuple[int, int]]


@dataclass(frozen=True)
class Feature:
    kind: int  # POINT, LINE or POLYGON
    fields: dict[str, object]
    # A line is a path. A polygon's ring is a path that ends where it began.
    paths: list[Path]


@dataclass(frozen=True)
class Layer:
    name: str
    extent: int
    features: list[Feature] = field(default_factory=list)


def _varint(buf: bytes, pos: int) -> tuple[int, int]:
    value = shift = 0
    while True:
        if pos >= len(buf) or shift > 63:
            raise LayoutChanged("a tile ends in the middle of a number")
        byte = buf[pos]
        pos += 1
        value |= (byte & 0x7F) << shift
        if not byte & 0x80:
            return value, pos
        shift += 7


def _fields(buf: bytes):
    """(field number, wire type, value) for each field of one message."""
    pos = 0
    while pos < len(buf):
        key, pos = _varint(buf, pos)
        number, wire = key >> 3, key & 7
        if wire == 0:
            value, pos = _varint(buf, pos)
        elif wire == 2:
            size, pos = _varint(buf, pos)
            if pos + size > len(buf):
                raise LayoutChanged("a tile ends in the middle of a field")
            value, pos = buf[pos : pos + size], pos + size
        elif wire in (1, 5):
            size = 8 if wire == 1 else 4
            if pos + size > len(buf):
                raise LayoutChanged("a tile ends in the middle of a field")
            value, pos = buf[pos : pos + size], pos + size
        else:
            raise LayoutChanged(f"a tile holds a field of an unknown kind: {wire}")
        yield number, wire, value


def _packed(buf: bytes) -> list[int]:
    out, pos = [], 0
    while pos < len(buf):
        value, pos = _varint(buf, pos)
        out.append(value)
    return out


def _zigzag(n: int) -> int:
    return (n >> 1) ^ -(n & 1)


def _value(buf: bytes) -> object:
    for number, wire, raw in _fields(buf):
        if number == 1 and wire == 2:
            return raw.decode("utf-8", "replace")
        if number == 2 and wire == 5:
            return struct.unpack("<f", raw)[0]
        if number == 3 and wire == 1:
            return struct.unpack("<d", raw)[0]
        if number in (4, 5) and wire == 0:
            return raw - (1 << 64) if number == 4 and raw >> 63 else raw
        if number == 6 and wire == 0:
            return _zigzag(raw)
        if number == 7 and wire == 0:
            return bool(raw)
    return None


def _paths(commands: list[int], kind: int) -> list[Path]:
    paths: list[Path] = []
    x = y = 0
    i = 0
    current: Path | None = None
    while i < len(commands):
        command, count = commands[i] & 7, commands[i] >> 3
        i += 1
        if command == _CLOSE:
            if current:
                current.append(current[0])
            continue
        if command not in (_MOVE, _LINE) or i + 2 * count > len(commands):
            raise LayoutChanged("a tile's geometry cannot be read")
        for _ in range(count):
            x += _zigzag(commands[i])
            y += _zigzag(commands[i + 1])
            i += 2
            if command == _MOVE:
                current = [(x, y)]
                paths.append(current)
            elif current is None:
                raise LayoutChanged("a tile's geometry draws before it moves")
            else:
                current.append((x, y))
    if kind == POINT:
        return paths
    return [p for p in paths if len(p) >= 2]


def _layer(buf: bytes) -> Layer:
    name, extent = None, 4096
    keys: list[str] = []
    values: list[object] = []
    raw_features: list[bytes] = []
    for number, wire, raw in _fields(buf):
        if number == 1 and wire == 2:
            name = raw.decode("utf-8", "replace")
        elif number == 2 and wire == 2:
            raw_features.append(raw)
        elif number == 3 and wire == 2:
            keys.append(raw.decode("utf-8", "replace"))
        elif number == 4 and wire == 2:
            values.append(_value(raw))
        elif number == 5 and wire == 0:
            extent = raw
    if name is None or extent <= 0:
        raise LayoutChanged("a tile's layer has no name or no grid")
    features = []
    for raw_feature in raw_features:
        kind, tags, commands = 0, [], []
        for number, wire, raw in _fields(raw_feature):
            if number == 2:
                tags = _packed(raw) if wire == 2 else [*tags, raw]
            elif number == 3 and wire == 0:
                kind = raw
            elif number == 4:
                commands = _packed(raw) if wire == 2 else [*commands, raw]
        if len(tags) % 2 or any(
            k >= len(keys) or v >= len(values) for k, v in zip(tags[::2], tags[1::2], strict=True)
        ):
            raise LayoutChanged("a tile's feature names a field the layer does not hold")
        fields = {keys[k]: values[v] for k, v in zip(tags[::2], tags[1::2], strict=True)}
        if kind in (POINT, LINE, POLYGON):
            features.append(Feature(kind, fields, _paths(commands, kind)))
    return Layer(name, extent, features)


def decode(body: bytes) -> list[Layer]:
    """The layers of one tile. An empty body is an empty tile."""
    try:
        return [_layer(raw) for number, wire, raw in _fields(body) if number == 3 and wire == 2]
    except (IndexError, struct.error, UnicodeError) as exc:
        raise LayoutChanged(f"a tile cannot be read: {exc}") from exc
