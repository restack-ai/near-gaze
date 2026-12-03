import csv
import io
import tarfile
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from near_gaze import gaze
from near_gaze.cache import open_cache
from near_gaze.datasets import vrgaze

FIXTURES = Path(__file__).parent / "fixtures" / "vrgaze"


def test_each_eye_faces_its_camera_where_the_convention_says():
    """Real frames of 20 VRGaze subjects (id001 to id027), 60 per eye each.

    axis_ratio is the minor/major axis ratio of the dark pupil segmented in the 400x400 release image, so it is
    largest when the eye points at its camera. Supplement Fig. 9 shows each camera below its eye at the outer corner
    of the lens. So in the head frame the left eye faces its camera when the gaze points down and to the subject's
    left (+x, -y), and the right eye when it points down and to the subject's right (-x, -y).
    """
    with open(FIXTURES / "pupil_shape.csv", newline="") as f:
        rows = list(csv.DictReader(f))
    subjects = sorted({r["image"][:5] for r in rows})
    assert len(subjects) >= 10
    for suffix, x_sign in (("_L.jpg", 1), ("_R_flipped.jpg", -1)):
        eye = [r for r in rows if r["image"].endswith(suffix)]
        v = vrgaze.to_canonical(np.array([float(r["yaw_deg"]) for r in eye]), np.array([float(r["pitch_deg"]) for r in eye]))
        ratio = np.array([float(r["axis_ratio"]) for r in eye])
        who = np.array([r["image"][:5] for r in eye])
        offsets = (who[:, None] == np.array(subjects)[None]).astype(float)
        coef, *_ = np.linalg.lstsq(np.c_[v[:, :2], offsets], ratio, rcond=None)
        assert np.sign(coef[0]) == x_sign, suffix
        assert coef[1] < 0, suffix
        for s in subjects:
            m = who == s
            per_subject, *_ = np.linalg.lstsq(np.c_[v[m, :2], np.ones(m.sum())], ratio[m], rcond=None)
            assert np.sign(per_subject[0]) == x_sign, (s, suffix)


def test_label_ok_waits_for_the_eye_after_the_target_moves():
    hold = np.zeros((30, 2))
    jump = np.tile([20.0, 0.0], (30, 1))
    slow = np.c_[20.0 + 0.5 * np.arange(1, 11), np.zeros(10)]
    fast = np.c_[25.0 + 2.0 * np.arange(1, 6), np.zeros(5)]
    rest = np.tile([35.0, 0.0], (30, 1))
    ok = vrgaze.label_ok(np.concatenate([hold, jump, slow, fast, rest]))
    expected = np.zeros(105, bool)
    expected[20:30] = True  # 20 frames after the session start
    expected[50:70] = True  # 20 frames after the jump at frame 30, and slow pursuit does not reset the count
    expected[94:] = True  # 20 frames after the last fast step at frame 74
    np.testing.assert_array_equal(ok, expected)


def _jpeg(value: int) -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (400, 400), (value,) * 3).save(buf, "JPEG", quality=95)
    return buf.getvalue()


def _shade(frame: int, eye: str) -> int:
    return 40 + 6 * frame if eye == "L" else 220 - 6 * frame


def make_release(root: Path, sessions: dict[str, tuple[str, int]], static=(), drop=()) -> dict:
    """A tiny VRGaze-shaped release. sessions maps 'idNNN/S/T' to (split, frames).

    Frame k of a session has label (0.5 k, -0.25 k), stamp 33 k ms, and flat images whose gray level encodes k and the eye.
    `static` lists (L path, yaw, pitch) rows for the static CSV. `drop` lists tar member names to leave out.
    """
    rows = {"train": [], "val": []}
    tars: dict[str, list] = {}
    for name, (split, n) in sessions.items():
        for k in range(n):
            stem = f"{name}/{33 * k}"
            rows[split].append([f"{stem}_L.jpg", f"{stem}_R_flipped.jpg", f"{0.5 * k:.4f}", f"{-0.25 * k:.4f}"])
            for eye, suffix in (("L", "_L.jpg"), ("R", "_R_flipped.jpg")):
                if stem + suffix not in drop:
                    tars.setdefault((split, name[:5]), []).append((stem + suffix, _jpeg(_shade(k, eye))))
    for split in ("train", "val"):
        (root / split).mkdir(parents=True, exist_ok=True)
        with open(root / f"metadata_{split}.csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["image_l", "image_r", "gaze_yaw_degrees", "gaze_pitch_degrees"])
            w.writerows(reversed(rows[split]))
        with open(root / f"metadata_{split}_static_points.csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["image_l", "image_r", "gaze_yaw_degrees", "gaze_pitch_degrees"])
            if split == "train":
                w.writerows([p, p.replace("_L.jpg", "_R_fliped.jpg"), y, q] for p, y, q in static)
    for (split, subject), members in tars.items():
        with tarfile.open(root / split / f"{subject}.tar.gz", "w:gz") as tf:
            for name, data in members:
                info = tarfile.TarInfo(name)
                info.size = len(data)
                tf.addfile(info, io.BytesIO(data))
    return rows


SESSIONS = {
    "id001/1/1": ("train", 6),
    "id001/1/2": ("train", 3),
    "id002/3/1": ("train", 24),
    "id103/2/1": ("val", 5),
}


def test_prepare_writes_pairs_labels_and_masks(tmp_path):
    src, out = tmp_path / "src", tmp_path / "cache"
    static = [
        ("id001/1/1/99_L.jpg", "0", "0"),  # frame 3, odd, so only the static rule keeps it
        ("id002/3/1/132_L.jpg", "1", "1"),  # frame 4, listed twice with different labels
        ("id002/3/1/132_L.jpg", "1", "-1"),
        ("id010/1/1/0_L.jpg", "0", "0"),  # a subject that is not in the release
    ]
    make_release(src, SESSIONS, static=static)
    vrgaze.prepare(src, out, stride=2, workers=2)
    cache = open_cache(out)
    meta = cache.meta

    assert meta.dataset == "vrgaze" and meta.label_kind == "target"
    assert (meta.height, meta.width) == (200, 200)
    assert meta.mirrored == (False, True)
    assert meta.subjects == ("id001", "id002", "id103")
    assert meta.sessions == ("id001/1/1", "id001/1/2", "id002/3/1", "id103/2/1")
    assert meta.test_subjects == ("id103",)

    sessions = [meta.sessions[s] for s in cache.session]
    kept = list(zip(sessions, cache.frame.tolist()))
    expected = [("id001/1/1", k) for k in (0, 2, 3, 4)] + [("id001/1/2", k) for k in (0, 2)]
    expected += [("id002/3/1", k) for k in range(0, 24, 2)] + [("id103/2/1", k) for k in (0, 2, 4)]
    assert kept == expected
    assert [meta.subjects[s] for s in cache.subject] == [s[:5] for s, _ in expected]

    assert cache.images.shape == (len(expected), 2, 200, 200)
    for row, (_, k) in enumerate(expected):
        assert abs(cache.images[row, 0].mean() - _shade(k, "L")) < 2
        assert abs(cache.images[row, 1].mean() - _shade(k, "R")) < 2

    yaw, pitch = gaze.to_yaw_pitch(cache.gaze.astype(np.float64))
    k = cache.frame.astype(np.float64)
    np.testing.assert_allclose(np.degrees(yaw), -0.5 * k, atol=1e-4)
    np.testing.assert_allclose(np.degrees(pitch), -0.25 * k, atol=1e-4)

    assert [kept[i] for i in np.flatnonzero(cache.masks["static"])] == [("id001/1/1", 3)]
    assert [kept[i] for i in np.flatnonzero(cache.masks["label_ok"])] == [("id002/3/1", 20), ("id002/3/1", 22)]


def test_prepare_is_safe_to_rerun(tmp_path, capsys):
    src, out = tmp_path / "src", tmp_path / "cache"
    make_release(src, SESSIONS)
    vrgaze.prepare(src, out, stride=2, workers=2)
    stamp = (out / "images.npy").stat().st_mtime_ns
    vrgaze.prepare(src, out, stride=2, workers=2)
    assert (out / "images.npy").stat().st_mtime_ns == stamp
    assert "already complete" in capsys.readouterr().out
    with pytest.raises(SystemExit):
        vrgaze.prepare(src, out, stride=3, workers=2)
    assert len(open_cache(out)) == 20


def test_a_subject_in_both_splits_is_rejected(tmp_path):
    src = tmp_path / "src"
    make_release(src, {"id001/1/1": ("train", 4), "id001/2/1": ("val", 4)})
    with pytest.raises(ValueError, match="both"):
        vrgaze.prepare(src, tmp_path / "cache", stride=2, workers=1)


def test_a_missing_image_fails_and_leaves_no_cache(tmp_path):
    src, out = tmp_path / "src", tmp_path / "cache"
    make_release(src, SESSIONS, drop={"id002/3/1/66_R_flipped.jpg"})
    with pytest.raises(SystemExit, match="id002"):
        vrgaze.prepare(src, out, stride=2, workers=2)
    assert not (out / "meta.json").exists()
