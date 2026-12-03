import dataclasses
import http.server
import io
import re
import threading
import zipfile

import numpy as np
import pytest

from near_gaze import remote_zip

SECRET = "sig=s3cr3t-token"
CONTENT = {
    "data/a.bin": np.random.default_rng(0).integers(0, 4, 300_000, dtype=np.uint8).tobytes(),
    "data/b.txt": b"stored member\n" * 100,
    "data/c.bin": bytes(range(256)) * 2000,
    "skip/d.bin": b"not chosen" * 1000,
}


def make_zip() -> bytes:
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as zf:
        for name, data in CONTENT.items():
            zf.writestr(name, data, zipfile.ZIP_STORED if name.endswith(".txt") else zipfile.ZIP_DEFLATED)
    return out.getvalue()


class RangeHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        server = self.server
        if self.path != f"/archive.zip?{SECRET}":
            self.send_error(403)
            return
        blob = server.blob
        first, last = re.fullmatch(r"bytes=(\d*)-(\d*)", self.headers["Range"]).groups()
        start, end = (max(len(blob) - int(last), 0), len(blob)) if first == "" else (int(first), int(last) + 1)
        server.requests.append((start, end))
        body = blob[start:end]
        if server.flip:
            body = bytes([body[0] ^ 1]) + body[1:]
        self.send_response(206)
        self.send_header("Content-Range", f"bytes {start}-{end - 1}/{len(blob)}")
        self.send_header("Content-Length", str(end - start))
        self.end_headers()
        if server.cut_after:
            body, server.cut_after = body[: server.cut_after], 0
        self.wfile.write(body)

    def log_message(self, *args):
        pass


@pytest.fixture
def server(monkeypatch):
    monkeypatch.setattr(remote_zip.time, "sleep", lambda s: None)
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), RangeHandler)
    httpd.blob, httpd.requests, httpd.flip, httpd.cut_after = make_zip(), [], False, 0
    httpd.url = f"http://127.0.0.1:{httpd.server_address[1]}/archive.zip?{SECRET}"
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    yield httpd
    httpd.shutdown()


def test_lists_every_member_in_one_request_for_a_small_zip(server):
    members = remote_zip.list_members(server.url)
    assert list(members) == list(CONTENT)
    assert [m.size for m in members.values()] == [len(v) for v in CONTENT.values()]
    assert len(server.requests) == 1
    assert remote_zip.list_members(server.url, size=len(server.blob)) == members


def test_fetches_only_the_chosen_members_and_a_rerun_downloads_nothing(server, tmp_path):
    members = remote_zip.list_members(server.url)
    chosen = [members[n] for n in ("data/a.bin", "data/b.txt", "data/c.bin")]
    remote_zip.fetch(server.url, chosen, tmp_path)
    for name in ("data/a.bin", "data/b.txt", "data/c.bin"):
        assert (tmp_path / name).read_bytes() == CONTENT[name]
    assert not (tmp_path / "skip").exists()
    assert sorted(p.name for p in (tmp_path / "data").iterdir()) == ["a.bin", "b.txt", "c.bin"]

    before = len(server.requests)
    remote_zip.fetch(server.url, chosen, tmp_path)
    assert len(server.requests) == before


def test_a_cut_connection_resumes_where_it_stopped(server, tmp_path):
    m = remote_zip.list_members(server.url)["data/a.bin"]
    server.cut_after = 5000
    remote_zip.fetch(server.url, [m], tmp_path)
    assert (tmp_path / "data/a.bin").read_bytes() == CONTENT["data/a.bin"]
    assert server.requests[-2:] == [(m.offset, m.end), (m.offset + 5000, m.end)]


def test_a_partial_download_from_a_killed_run_resumes(server, tmp_path):
    m = remote_zip.list_members(server.url)["data/a.bin"]
    (tmp_path / "data").mkdir()
    (tmp_path / "data/a.bin.part").write_bytes(server.blob[m.offset : m.offset + 1234])
    remote_zip.fetch(server.url, [m], tmp_path)
    assert (tmp_path / "data/a.bin").read_bytes() == CONTENT["data/a.bin"]
    assert server.requests[-1] == (m.offset + 1234, m.end)
    assert not (tmp_path / "data/a.bin.part").exists()


def test_corrupt_bytes_never_become_a_member_file(server, tmp_path):
    m = remote_zip.list_members(server.url)["data/c.bin"]
    server.flip = True
    with pytest.raises(RuntimeError):
        remote_zip.fetch(server.url, [m], tmp_path)
    assert [p.name for p in (tmp_path / "data").iterdir()] == []


def test_the_url_never_reaches_a_log_line_or_an_error(server, tmp_path, capsys):
    members = remote_zip.list_members(server.url)
    remote_zip.fetch(server.url, [members["data/a.bin"]], tmp_path)
    bad = server.url.replace(SECRET, "sig=wrong")
    with pytest.raises(RuntimeError) as listing_error:
        remote_zip.list_members(bad)
    with pytest.raises(RuntimeError) as fetch_error:
        remote_zip.fetch(bad, [members["data/b.txt"]], tmp_path)
    shown = capsys.readouterr().err + str(listing_error.value) + str(fetch_error.value)
    assert "403" in shown
    assert "s3cr3t" not in shown and "127.0.0.1" not in shown and "wrong" not in shown


def test_refuses_member_names_that_leave_the_folder(server, tmp_path):
    m = remote_zip.list_members(server.url)["data/b.txt"]
    for name in ("../b.txt", "/etc/b.txt", "data/../../b.txt"):
        with pytest.raises(ValueError):
            remote_zip.fetch(server.url, [dataclasses.replace(m, name=name)], tmp_path / "out")
    assert not (tmp_path / "out").exists()
