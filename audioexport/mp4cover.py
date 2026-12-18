"""Restore cover art omitted by FFmpeg's mdta MOV metadata writer."""

from __future__ import annotations

import struct
from collections.abc import Iterator
from pathlib import Path

from .errors import VerificationError

_CONTAINER_BOXES = {
    b"moov",
    b"udta",
    b"meta",
    b"ilst",
    b"trak",
    b"mdia",
    b"minf",
    b"stbl",
    b"edts",
    b"dinf",
}


def _invalid_mp4(message: str) -> VerificationError:
    return VerificationError(message, code="audioexport.cover_mismatch")


def _boxes(
    data: bytes | bytearray, start: int, end: int, parent: bytes = b""
) -> Iterator[tuple[int, int, int, bytes]]:
    position = start + (4 if parent == b"meta" else 0)
    while position + 8 <= end:
        size = struct.unpack_from(">I", data, position)[0]
        kind = bytes(data[position + 4 : position + 8])
        header_size = 8
        if size == 1:
            if position + 16 > end:
                raise _invalid_mp4("invalid extended MP4 atom header")
            size = struct.unpack_from(">Q", data, position + 8)[0]
            header_size = 16
        elif size == 0:
            size = end - position
        if size < header_size or position + size > end:
            raise _invalid_mp4("invalid MP4 atom size")
        yield position, size, header_size, kind
        position += size
    if position != end:
        raise _invalid_mp4("invalid trailing bytes in MP4 atom")


def _find_mdta_ilst(
    data: bytes | bytearray,
) -> tuple[
    tuple[int, int, int, bytes],
    tuple[int, int, int, bytes],
    tuple[int, int, int, bytes],
    tuple[int, int, int, bytes],
]:
    for moov in _boxes(data, 0, len(data)):
        moov_position, moov_size, moov_header, moov_type = moov
        if moov_type != b"moov":
            continue
        for udta in _boxes(data, moov_position + moov_header, moov_position + moov_size, moov_type):
            udta_position, udta_size, udta_header, udta_type = udta
            if udta_type != b"udta":
                continue
            for meta in _boxes(
                data, udta_position + udta_header, udta_position + udta_size, udta_type
            ):
                meta_position, meta_size, meta_header, meta_type = meta
                if meta_type != b"meta":
                    continue
                meta_children = tuple(
                    _boxes(data, meta_position + meta_header, meta_position + meta_size, meta_type)
                )
                handler = next((box for box in meta_children if box[3] == b"hdlr"), None)
                ilst = next((box for box in meta_children if box[3] == b"ilst"), None)
                if handler is None or ilst is None:
                    continue
                handler_start = handler[0] + handler[2]
                if b"mdta" not in data[handler_start : handler[0] + handler[1]]:
                    continue
                return moov, udta, meta, ilst
    raise _invalid_mp4("FFmpeg output lacks mdta metadata atoms")


def _write_box_size(data: bytearray, box: tuple[int, int, int, bytes], amount: int) -> None:
    position, size, header_size, _ = box
    new_size = size + amount
    if header_size == 16:
        struct.pack_into(">Q", data, position + 8, new_size)
    elif new_size <= 0xFFFFFFFF:
        struct.pack_into(">I", data, position, new_size)
    else:
        raise _invalid_mp4("MP4 metadata atoms exceed the supported size")


def _adjust_chunk_offsets(
    data: bytearray,
    box: tuple[int, int, int, bytes],
    insertion: int,
    amount: int,
) -> None:
    position, size, header_size, kind = box
    for child in _boxes(data, position + header_size, position + size, kind):
        child_position, child_size, child_header, child_type = child
        if child_type in {b"stco", b"co64"}:
            width = 4 if child_type == b"stco" else 8
            if child_size < child_header + 8:
                raise _invalid_mp4("invalid MP4 chunk-offset atom")
            count = struct.unpack_from(">I", data, child_position + child_header + 4)[0]
            if child_size < child_header + 8 + count * width:
                raise _invalid_mp4("truncated MP4 chunk-offset table")
            code = ">I" if width == 4 else ">Q"
            for index in range(count):
                offset_position = child_position + child_header + 8 + index * width
                offset = struct.unpack_from(code, data, offset_position)[0]
                if offset >= insertion:
                    adjusted = offset + amount
                    if width == 4 and adjusted > 0xFFFFFFFF:
                        raise _invalid_mp4("MP4 chunk offset exceeds stco capacity")
                    struct.pack_into(code, data, offset_position, adjusted)
        elif child_type in _CONTAINER_BOXES:
            _adjust_chunk_offsets(data, child, insertion, amount)


def restore_mdta_cover(path: Path, cover: Path) -> None:
    """Insert a JPEG/PNG covr item into an FFmpeg mdta MOV file."""
    try:
        data = bytearray(path.read_bytes())
        image = cover.read_bytes()
    except OSError as exc:
        raise _invalid_mp4(f"could not read cover art for mdta output: {exc}") from exc
    if not image:
        raise _invalid_mp4("cover art is empty")
    if image.startswith(b"\xff\xd8\xff"):
        image_type = 13
    elif image.startswith(b"\x89PNG\r\n\x1a\n"):
        image_type = 14
    else:
        raise _invalid_mp4("cover art is not a JPEG or PNG image")

    moov, udta, meta, ilst = _find_mdta_ilst(data)
    ilst_position, ilst_size, ilst_header, ilst_type = ilst
    ilst_items = _boxes(data, ilst_position + ilst_header, ilst_position + ilst_size, ilst_type)
    if any(item[3] == b"covr" for item in ilst_items):
        return

    data_atom = struct.pack(">I4sII", len(image) + 16, b"data", image_type, 0) + image
    covr_atom = struct.pack(">I4s", len(data_atom) + 8, b"covr") + data_atom
    insertion = ilst_position + ilst_size
    _adjust_chunk_offsets(data, moov, insertion, len(covr_atom))
    for box in (ilst, meta, udta, moov):
        _write_box_size(data, box, len(covr_atom))
    data[insertion:insertion] = covr_atom
    path.write_bytes(data)
