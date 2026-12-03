"""Read chosen members of a remote zip with HTTP range requests, without downloading the whole archive.

list_members reads the central directory. fetch writes members into a local folder under their zip names.
A rerun skips finished members and resumes a member whose download stopped partway.

URLs may carry signed credentials, so no log line or error message in this module contains one.
"""

import http.client
import re
import sys
import time
import urllib.error
import urllib.request
import zipfile
import zlib
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

CONNECTIONS = 8
TAIL = 1 << 17  # covers the end-of-directory record, a maximal comment, and the zip64 records
RUN_BYTES = 8 << 20  # adjacent members share one request up to this size
BLOCK = 1 << 20
ATTEMPTS = 5
TIMEOUT = 60


@dataclass(frozen=True)
class Member:
    name: str
    offset: int  # start of the local header
    end: int  # the next member's offset, or the start of the central directory
    compress_type: int  # 0 stored, 8 deflate
    compress_size: int
    size: int
    crc: int


class Corrupt(Exception):
    """Downloaded bytes do not match the central directory."""


RETRYABLE = (OSError, http.client.HTTPException, Corrupt)


def list_members(url: str, size: int | None = None) -> dict[str, Member]:
    """Every member of the zip at url, in archive order. Pass size when the caller already knows it."""
    with zipfile.ZipFile(_RangeFile(url, size)) as zf:
        infos = sorted(zf.infolist(), key=lambda i: i.header_offset)
        ends = [i.header_offset for i in infos[1:]] + [zf.start_dir]
    return {
        i.filename: Member(i.filename, i.header_offset, end, i.compress_type, i.compress_size, i.file_size, i.CRC)
        for i, end in zip(infos, ends)
    }


def fetch(url: str, members, dst: Path, connections: int = CONNECTIONS) -> None:
    """Write each member to dst/<member name>. If a member fails, finish the others, then raise."""
    dst, members = Path(dst), list(members)
    for m in members:
        _path(dst, m.name)
        if m.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED):
            raise ValueError(f"{m.name}: compression type {m.compress_type} is not supported")
    todo = sorted((m for m in members if not _done(dst, m)), key=lambda m: m.offset)
    total = sum(m.end - m.offset for m in todo)
    _log(f"{len(todo)} of {len(members)} members to download, {total / 1e6:.1f} MB")
    received, failed, start, last_log = 0, 0, time.monotonic(), time.monotonic()
    with ThreadPoolExecutor(connections) as pool:
        for future in as_completed([pool.submit(_fetch_run, url, run, dst) for run in _runs(todo)]):
            try:
                received += future.result()
            except RuntimeError as e:
                failed += 1
                _log(str(e))
            if time.monotonic() - last_log > 30:
                last_log = time.monotonic()
                _log(f"{received / 1e6:.1f} of {total / 1e6:.1f} MB, {received / (last_log - start) / 1e6:.2f} MB/s")
    _log(f"received {received / 1e6:.1f} MB in {time.monotonic() - start:.0f} s")
    if failed:
        raise RuntimeError(f"{failed} runs of members failed; rerun to resume")


def _log(message: str) -> None:
    print(f"remote_zip: {message}", file=sys.stderr, flush=True)


def _path(dst: Path, name: str) -> Path:
    parts = PurePosixPath(name).parts
    if not parts or name.endswith("/") or "\\" in name or parts[0] == "/" or ".." in parts:
        raise ValueError(f"refusing member name {name!r}")
    return dst.joinpath(*parts)


def _part(dst: Path, m: Member) -> Path:
    path = _path(dst, m.name)
    return path.with_name(path.name + ".part")


def _done(dst: Path, m: Member) -> bool:
    path = _path(dst, m.name)
    return path.is_file() and path.stat().st_size == m.size


def _runs(members: list[Member]) -> list[list[Member]]:
    runs: list[list[Member]] = []
    for m in members:
        if runs and runs[-1][-1].end == m.offset and m.end - runs[-1][0].offset <= RUN_BYTES:
            runs[-1].append(m)
        else:
            runs.append([m])
    return runs


def _permanent(e: Exception) -> bool:
    return isinstance(e, urllib.error.HTTPError) and 400 <= e.code < 500 and e.code not in (408, 429)


def _fetch_run(url: str, run: list[Member], dst: Path) -> int:
    """Download one run of adjacent members. Gives up after ATTEMPTS failures in a row that made no progress."""
    received, errors, stuck_at = 0, 0, None
    while todo := [m for m in run if not _done(dst, m)]:
        first, part = todo[0], _part(dst, todo[0])
        have = part.stat().st_size if part.exists() else 0
        span = first.end - first.offset
        try:
            if have > span:
                part.unlink()
            elif have == span:
                _finish(dst, first)
            else:
                received += _stream(url, todo, dst, have)
        except RETRYABLE as e:
            errors = errors + 1 if stuck_at == (first.name, have) else 1
            stuck_at = (first.name, have)
            if errors == ATTEMPTS or _permanent(e):
                raise RuntimeError(f"{first.name}: gave up after {errors} attempts: {type(e).__name__}: {e}") from None
            time.sleep(2**errors)
    return received


def _stream(url: str, todo: list[Member], dst: Path, have: int) -> int:
    """Download adjacent members in archive order, resuming the first one at byte `have` of its span."""
    received = 0
    with _open(url, todo[0].offset + have, todo[-1].end)[0] as resp:
        for i, m in enumerate(todo):
            part = _part(dst, m)
            part.parent.mkdir(parents=True, exist_ok=True)
            need = m.end - m.offset - (have if i == 0 else 0)
            with open(part, "ab" if i == 0 else "wb") as f:
                while need:
                    block = resp.read(min(BLOCK, need))
                    if not block:
                        raise http.client.IncompleteRead(b"", need)
                    f.write(block)
                    need -= len(block)
                    received += len(block)
            _finish(dst, m)
    return received


def _finish(dst: Path, m: Member) -> None:
    """Check a complete .part against the central directory, then move its content into place."""
    part, path = _part(dst, m), _path(dst, m.name)
    tmp = path.with_name(path.name + ".tmp")
    crc = size = 0
    try:
        with open(part, "rb") as src, open(tmp, "wb") as out:
            header = src.read(30)
            if header[:4] != b"PK\x03\x04":
                raise Corrupt("no local file header at the member offset")
            src.seek(30 + int.from_bytes(header[26:28], "little") + int.from_bytes(header[28:30], "little"))
            inflate = zlib.decompressobj(-zlib.MAX_WBITS) if m.compress_type == zipfile.ZIP_DEFLATED else None
            left = m.compress_size
            while left:
                block = src.read(min(BLOCK, left))
                if not block:
                    raise Corrupt("member data is shorter than the central directory says")
                left -= len(block)
                data = inflate.decompress(block) + (b"" if left else inflate.flush()) if inflate else block
                crc, size = zlib.crc32(data, crc), size + len(data)
                out.write(data)
        if (crc, size) != (m.crc, m.size):
            raise Corrupt("CRC or size does not match the central directory")
    except (Corrupt, zlib.error) as e:
        part.unlink()
        tmp.unlink(missing_ok=True)
        raise Corrupt(f"{m.name}: {e}") from None
    tmp.replace(path)
    part.unlink()


def _open(url: str, start: int, end: int | None):
    """Open a range request for bytes [start, end), or for the last -start bytes when start is negative.

    Returns the response, the offset of its first byte, and the file size.
    """
    spec = f"bytes={start}" if start < 0 else f"bytes={start}-{end - 1}"
    resp = urllib.request.urlopen(urllib.request.Request(url, headers={"Range": spec}), timeout=TIMEOUT)
    got = re.fullmatch(r"bytes (\d+)-(\d+)/(\d+)", resp.headers.get("Content-Range", ""))
    if resp.status != 206 or not got or (start >= 0 and (int(got[1]), int(got[2]) + 1) != (start, end)):
        resp.close()
        raise http.client.HTTPException(f"server did not honour the byte range (status {resp.status})")
    return resp, int(got[1]), int(got[3])


def _get(url: str, start: int, end: int | None) -> tuple[bytes, int, int]:
    """_open with retries, read to the end. http.client raises IncompleteRead when the body is short."""
    for attempt in range(1, ATTEMPTS + 1):
        try:
            resp, first, size = _open(url, start, end)
            with resp:
                return resp.read(), first, size
        except RETRYABLE as e:
            if attempt == ATTEMPTS or _permanent(e):
                raise RuntimeError(f"range request gave up after {attempt} attempts: {type(e).__name__}: {e}") from None
            time.sleep(2**attempt)
    raise AssertionError("unreachable")


class _RangeFile:
    """The seekable read-only file that zipfile needs. Serves the tail from memory and the rest over HTTP."""

    def __init__(self, url: str, size: int | None):
        self.url, self.pos = url, 0
        start, end = (-TAIL, None) if size is None else (max(size - TAIL, 0), size)
        self.tail, self.tail_start, self.size = _get(url, start, end)

    def seek(self, offset: int, whence: int = 0) -> int:
        self.pos = (0, self.pos, self.size)[whence] + offset
        return self.pos

    def tell(self) -> int:
        return self.pos

    def read(self, n: int = -1) -> bytes:
        end = self.size if n < 0 else min(self.size, self.pos + n)
        data = b""
        if self.pos < self.tail_start:
            data = self._parallel(self.pos, min(end, self.tail_start))
        if end > self.tail_start:
            data += self.tail[max(self.pos, self.tail_start) - self.tail_start : end - self.tail_start]
        self.pos += len(data)
        return data

    def _parallel(self, start: int, end: int) -> bytes:
        step = max(BLOCK, -(-(end - start) // CONNECTIONS))
        bounds = [(a, min(a + step, end)) for a in range(start, end, step)]
        with ThreadPoolExecutor(CONNECTIONS) as pool:
            return b"".join(pool.map(lambda b: _get(self.url, *b)[0], bounds))
