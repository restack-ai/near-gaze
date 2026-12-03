import csv
import hashlib
import http.server
import io
import json
import re
import threading
import zipfile
from pathlib import Path

import numpy as np
import pytest

from near_gaze import gaze
from near_gaze.cache import open_cache
from near_gaze.datasets import nymeria

SEQUENCES = [
    csv_path
    for folder in sorted(Path("data/nymeria/sequences").glob("*"))[:3]
    for csv_path in sorted(folder.glob("recording_head/mps/eye_gaze/*_eye_gaze.csv"))
]
CACHES = sorted(p.parent for p in Path("data/cache/nymeria").glob("*/meta.json"))


def offer(sequence, participant, personalized=True, cost=100):
    return nymeria.Candidate(sequence, participant, personalized, (nymeria.ET,), cost, cost, 900.0)


def test_read_gaze_reads_both_mps_layouts(tmp_path):
    quarter = np.pi / 4
    old = tmp_path / "old.csv"
    old.write_text(f"tracking_timestamp_us,yaw_rads_cpf,pitch_rads_cpf,depth_m\n10,{quarter},0.0,\n20,,,\n")
    new = tmp_path / "new.csv"
    new.write_text(
        "tracking_timestamp_us,left_yaw_rads_cpf,right_yaw_rads_cpf,pitch_rads_cpf,depth_m\n"
        f"10,{np.arctan(0.2)},0.0,{quarter},1.0\n"
    )

    t_old, v_old = nymeria.read_gaze(old)
    assert t_old.tolist() == [10, 20]
    np.testing.assert_allclose(v_old[0], [np.sqrt(0.5), 0, np.sqrt(0.5)], atol=1e-12)
    assert np.isnan(v_old[1]).all()

    _, v_new = nymeria.read_gaze(new)
    np.testing.assert_allclose(v_new[0], np.array([0.1, 1.0, 1.0]) / np.sqrt(2.01), atol=1e-12)


def test_choose_takes_one_sequence_per_participant_and_prefers_personalized_gaze():
    candidates = [offer(f"a{i}", "ann", personalized=i == 3) for i in range(6)]
    candidates += [offer(f"b{i}", "bob", personalized=False) for i in range(3)]
    candidates += [offer("c0", "cat")]
    chosen = nymeria.choose(candidates, budget=10**9)
    assert sorted(c.participant for c in chosen) == ["ann", "bob", "cat"]
    assert {c.participant: c.sequence for c in chosen}["ann"] == "a3"


def test_choose_keeps_the_most_participants_that_fit_the_budget():
    costs = {"p0": 50, "p1": 10, "p2": 40, "p3": 20, "p4": 30}
    chosen = nymeria.choose([offer(f"s-{p}", p, cost=c) for p, c in costs.items()], budget=65)
    assert sorted(c.participant for c in chosen) == ["p1", "p3", "p4"]


def test_choose_does_not_favour_small_files_and_ignores_input_order():
    rng = np.random.default_rng(0)
    candidates = [
        offer(f"seq{p}_{k}", f"p{p}", cost=int(size))
        for p in range(400)
        for k, size in enumerate(rng.permutation([100, 200, 300, 400]))
    ]
    chosen = nymeria.choose(candidates, budget=10**12)
    assert nymeria.choose(candidates[::-1], budget=10**12) == chosen
    smallest = np.mean([c.cost == 100 for c in chosen])
    assert 0.18 < smallest < 0.32  # a quarter when the pick ignores size


def test_select_pairs_each_frame_with_the_gaze_row_of_its_truncated_microsecond():
    t_frames = nymeria.frame_us(np.array([1_000_787, 1_100_787, 1_200_787, 1_300_787, 1_400_787, 1_500_787]))
    np.testing.assert_array_equal(t_frames, [1000, 1100, 1200, 1300, 1400, 1500])
    vectors = gaze.from_tangents(np.linspace(-0.5, 0.5, 6), np.zeros(6))
    rows = [5, 3, 0, 2, 4]  # the CSV is out of order and has no row for frame 1
    general = (t_frames[rows], vectors[rows])
    frames, label, general_out, personalized = nymeria.select(t_frames, general, None, stride=2)
    np.testing.assert_array_equal(frames, [0, 2, 4])
    np.testing.assert_array_equal(label, vectors[[0, 2, 4]])
    np.testing.assert_array_equal(general_out, vectors[[0, 2, 4]])
    assert not personalized.any()
    frames, *_ = nymeria.select(t_frames, general, None, stride=1)
    np.testing.assert_array_equal(frames, [0, 2, 3, 4, 5])


def test_select_takes_the_personalized_gaze_where_its_row_has_a_value():
    t_frames = np.arange(4, dtype=np.int64) * 100
    general = (t_frames, gaze.from_tangents(np.zeros(4), np.zeros(4)))
    own = gaze.from_tangents(np.full(4, 0.1), np.full(4, -0.1))
    own[1] = np.nan
    frames, label, general_out, personalized = nymeria.select(t_frames, general, (t_frames[:3], own[:3]), stride=1)
    np.testing.assert_array_equal(personalized, [True, False, True, False])
    np.testing.assert_array_equal(label[[0, 2]], own[[0, 2]])
    np.testing.assert_array_equal(label[[1, 3]], general[1][[1, 3]])
    np.testing.assert_array_equal(general_out, general[1])


def test_split_eyes_keeps_the_left_half_and_mirrors_the_right_half():
    frame = np.tile(np.arange(640) % 256, (240, 1)).astype(np.uint8)
    frame[:, 320:] = np.arange(320)[::-1] % 256
    eyes = nymeria.split_eyes(frame)
    assert eyes.shape == (2, 240, 320)
    np.testing.assert_array_equal(eyes[0], np.tile(np.arange(320) % 256, (240, 1)))
    np.testing.assert_array_equal(eyes[1], np.tile(np.arange(320) % 256, (240, 1)))


@pytest.mark.skipif(not SEQUENCES, reason="no fetched Nymeria gaze CSV under data/nymeria/sequences")
@pytest.mark.parametrize("path", SEQUENCES, ids=lambda p: f"{p.parents[3].name}/{p.stem}")
def test_label_points_from_the_head_origin_to_where_the_two_eye_rays_cross(path):
    """Real MPS rows. Each eye's ray starts at its tx/ty/tz_*_eye_cpf position with direction (tan yaw, tan pitch, 1).

    Where the rays cross in front of the face, the canonical label must point from the CPF origin, midway between the
    eyes, to the crossing point, and MPS's depth_m must be its distance, capped at 4 m. Mirroring x leaves that distance
    unchanged but moves the crossing behind the head, so the sign of x is settled by most rows crossing in front.
    Only the calibrated personalized gaze has to cross in front on most rows. The uncalibrated general gaze
    diverges on 55% of the rows of one wearer, 20230607_s1_barbara_wheeler_act3_qx6buy.
    """
    with open(path, newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["pitch_rads_cpf"]]
    col = {k: np.array([float(r[k]) for r in rows]) for k in rows[0] if k != "session_uid"}
    o1 = np.stack([col["tx_left_eye_cpf"], col["ty_left_eye_cpf"], col["tz_left_eye_cpf"]], 1)
    o2 = np.stack([col["tx_right_eye_cpf"], col["ty_right_eye_cpf"], col["tz_right_eye_cpf"]], 1)
    assert (o1[:, 0] > 0).all() and (o2[:, 0] < 0).all()
    tan_p = np.tan(col["pitch_rads_cpf"])
    d1 = np.stack([np.tan(col["left_yaw_rads_cpf"]), tan_p, np.ones(len(rows))], 1)
    d2 = np.stack([np.tan(col["right_yaw_rads_cpf"]), tan_p, np.ones(len(rows))], 1)
    # closest points o1 + s d1 and o2 + u d2 of two lines
    w = o1 - o2
    a, b, c = (d1 * d1).sum(1), (d1 * d2).sum(1), (d2 * d2).sum(1)
    d, e = (d1 * w).sum(1), (d2 * w).sum(1)
    s, u = (b * e - c * d) / (a * c - b * b), (a * e - b * d) / (a * c - b * b)
    point = (o1 + s[:, None] * d1 + o2 + u[:, None] * d2) / 2
    converge = s > 0
    assert converge.mean() > (0.5 if path.stem.startswith("personalized") else 0.0)
    label = nymeria.to_canonical(col["left_yaw_rads_cpf"], col["right_yaw_rads_cpf"], col["pitch_rads_cpf"])
    assert gaze.angular_error_deg(label[converge], point[converge]).max() < 1e-6
    distance = np.linalg.norm(point, axis=1)
    np.testing.assert_allclose(np.minimum(distance, 4.0)[converge], col["depth_m"][converge], rtol=1e-9)
    assert (np.sign(label[:, 0]) == np.sign(np.tan(col["left_yaw_rads_cpf"]) + np.tan(col["right_yaw_rads_cpf"]))).all()
    assert (np.sign(label[:, 1]) == np.sign(col["pitch_rads_cpf"])).all()


@pytest.mark.skipif(not CACHES, reason="no Nymeria cache under data/cache/nymeria")
@pytest.mark.parametrize("path", CACHES, ids=lambda p: p.name)
def test_cache_has_one_session_per_subject_and_labels_from_the_right_file(path):
    cache = open_cache(path)
    assert cache.meta.label_kind == "model" and cache.meta.mirrored == (False, True)
    assert (cache.meta.height, cache.meta.width) == (240, 320)
    pairs = np.unique(np.stack([cache.subject, cache.session], 1), axis=0)
    assert len(pairs) == len(np.unique(cache.subject)) == len(np.unique(cache.session))
    for subject, session in pairs:
        assert f"_{cache.meta.subjects[subject]}_act" in cache.meta.sessions[session]
    general, own = cache.extras["general"], cache.masks["personalized"]
    np.testing.assert_array_equal(cache.gaze[~own], general[~own])
    assert (gaze.angular_error_deg(cache.gaze[own], general[own]) > 0).mean() > 0.99
    np.testing.assert_allclose(np.linalg.norm(cache.gaze, axis=1), 1, atol=1e-6)


SECRET = "Signature=s3cr3t"


def make_release(root: Path, port: int) -> dict[str, bytes]:
    """Two participants, three sequences, each with a head zip, metadata, and a link file whose URLs carry SECRET."""
    blobs, links = {}, {}
    for seq, name, personalized in (("d_s0_ann_act0_x", "ann", True), ("d_s0_ann_act1_y", "ann", False), ("d_s0_bob_act0_z", "bob", True)):
        out = io.BytesIO()
        with zipfile.ZipFile(out, "w") as zf:
            zf.writestr("recording_head/data/motion.vrs", b"m" * 5000)
            zf.writestr(nymeria.ET, seq.encode() * 3000, zipfile.ZIP_DEFLATED)
            zf.writestr(nymeria.GENERAL, b"general\n" * 100, zipfile.ZIP_DEFLATED)
            if personalized:
                zf.writestr(nymeria.PERSONALIZED, b"personalized\n" * 100, zipfile.ZIP_DEFLATED)
        meta = json.dumps({"fake_name": name, "head_duration_sec": 900.0, "head_personalized_gaze": personalized}).encode()
        blobs[f"/{seq}.zip"], blobs[f"/{seq}.json"] = out.getvalue(), meta
        links[seq] = {
            "recording_head": {"file_size_bytes": len(out.getvalue()), "download_url": f"http://127.0.0.1:{port}/{seq}.zip?{SECRET}"},
            "metadata_json": {"sha1sum": hashlib.sha1(meta).hexdigest(), "download_url": f"http://127.0.0.1:{port}/{seq}.json?{SECRET}"},
        }
    root.mkdir(parents=True)
    (root / nymeria.LINKS).write_text(json.dumps({"sequences": links}))
    return blobs


class Server(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        path, _, query = self.path.partition("?")
        blob = self.server.blobs.get(path)
        if blob is None or query != SECRET:
            self.send_error(403)
            return
        spec = self.headers.get("Range")
        if spec is None:
            self.send_response(200)
            body = blob
        else:
            first, last = re.fullmatch(r"bytes=(\d*)-(\d*)", spec).groups()
            start, end = (len(blob) - int(last), len(blob)) if first == "" else (int(first), int(last) + 1)
            body = blob[start:end]
            self.send_response(206)
            self.send_header("Content-Range", f"bytes {start}-{end - 1}/{len(blob)}")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


def test_plan_and_fetch_take_only_the_eye_files_and_never_write_or_print_a_url(tmp_path, capsys):
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Server)
    httpd.blobs = make_release(tmp_path / "nymeria", httpd.server_address[1])
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    try:
        root = tmp_path / "nymeria"
        nymeria.plan(root)
        planned = json.loads((root / "plan.json").read_text())["sequences"]
        assert sorted(e["sequence"] for e in planned) == ["d_s0_ann_act0_x", "d_s0_bob_act0_z"]
        nymeria.fetch(root, None, jobs=2)
        nymeria.fetch(root, None, jobs=2)
    finally:
        httpd.shutdown()
    fetched = sorted(str(p.relative_to(root / "sequences")) for p in (root / "sequences").rglob("*") if p.is_file())
    assert fetched == sorted(f"{s}/{m}" for s in ("d_s0_ann_act0_x", "d_s0_bob_act0_z") for m in (nymeria.ET, nymeria.GENERAL, nymeria.PERSONALIZED))
    assert (root / "sequences/d_s0_bob_act0_z" / nymeria.ET).read_bytes() == b"d_s0_bob_act0_z" * 3000
    out = capsys.readouterr()
    assert SECRET not in out.out + out.err
    assert "already fetched" in out.err
    written = [p for p in root.rglob("*") if p.is_file() and p.name != nymeria.LINKS]
    assert not [p for p in written if SECRET.encode() in p.read_bytes()]
