import shutil
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from near_gaze.cache import open_cache
from near_gaze.datasets import rit_eyes

# Real rows: frames 0-9 of heads 1 and 2 of S-General, the metadata in the release's pickle format,
# and the pupil class of each frame's mask-withoutskin render.
FIXTURES = Path(__file__).parent / "fixtures" / "rit_eyes"
HEADS = ("1", "2")


def metadata(head):
    return rit_eyes.read_metadata(FIXTURES / "s-general" / head / f"{head}-general.p")


def pupil_miss_px(sign_az=1, sign_el=1):
    """Pixels between the rendered pupil and the label drawn through the frame's recorded camera.

    The scene has the eye centre at the origin, +X toward the subject's left, -Y forward and +Z up, and an
    eye radius of 1. The camera is orthographic: it sits at camera_3d_center, looks along (cam_az, cam_el)
    with +Z up, and its 640 px width spans ortho_scale scene units.
    """
    misses = []
    for head in HEADS:
        m = metadata(head)
        for f in range(10):
            ys, xs = np.nonzero(np.asarray(Image.open(FIXTURES / "pupil" / f"{head}_{f:04d}.png")))
            if not len(xs):
                continue
            x, y, z = rit_eyes.gaze_from_angles(sign_az * m["gaze_angle_az"][f], sign_el * m["gaze_angle_el"][f])
            pupil = np.array([x, -z, y])
            az, el = np.radians(m["cam_az"][f] - 90), np.radians(m["cam_el"][f])
            look = np.array([np.cos(el) * np.cos(az), np.cos(el) * np.sin(az), np.sin(el)])
            right = np.cross(look, [0, 0, 1])
            right /= np.linalg.norm(right)
            up = np.cross(right, look)
            scale, offset = 640 / m["ortho_scale"][f], pupil - m["camera_3d_center"][f]
            drawn = np.array([320 + scale * offset @ right, 240 - scale * offset @ up])
            misses.append(np.linalg.norm(drawn - [xs.mean(), ys.mean()]))
    return np.median(misses)


def test_label_lands_on_the_rendered_pupil():
    assert pupil_miss_px() < 12
    # A flipped sign misses by far more, so the check above pins both signs.
    assert pupil_miss_px(sign_az=-1) > 40
    assert pupil_miss_px(sign_el=-1) > 40


def test_label_axes_follow_the_head_frame():
    forward, left, up = (rit_eyes.gaze_from_angles(np.array(az), np.array(el)) for az, el in ((0, 0), (90, 0), (0, 90)))
    np.testing.assert_allclose([forward, left, up], np.eye(3)[[2, 0, 1]], atol=1e-12)


def test_reader_refuses_a_pickle_that_would_run_code(tmp_path):
    marker = tmp_path / "ran"
    evil = tmp_path / "evil.p"
    evil.write_bytes(f"cos\nsystem\n(S'touch {marker}'\ntR.".encode())
    with pytest.raises(Exception, match="not allowed"):
        rit_eyes.read_metadata(evil)
    assert not marker.exists()


def write_render(path: Path, mode: str) -> None:
    pixels = np.full((480, 640), 40, np.uint8)
    pixels[:, :80] = pixels[:, 560:] = 255
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(pixels).convert(mode).save(path, format="TIFF")


def test_prepare_writes_the_fetched_frames(tmp_path):
    src = tmp_path / "rit-eyes"
    shutil.copytree(FIXTURES / "s-general", src / "s-general")
    write_render(src / "s-general/1/synthetic/0003.tif", "RGB")
    write_render(src / "s-general/1/synthetic/0000.tif", "RGB")
    write_render(src / "s-general/2/synthetic/0005.tif", "RGBA")
    (src / "s-general/2/synthetic/0007.tif.part").write_bytes(b"unfinished")

    rit_eyes.prepare(src, tmp_path / "cache" / "s-general")
    cache = open_cache(tmp_path / "cache" / "s-general")

    assert cache.meta.label_kind == "rendered"
    # Every render shows the subject's left eye, the eye that VRGaze stores unmirrored.
    assert cache.meta.mirrored == (False,)
    assert cache.meta.subjects == tuple(str(h) for h in range(1, 25))
    assert cache.meta.test_subjects == ()
    assert cache.images.shape == (3, 1, rit_eyes.SIZE, rit_eyes.SIZE)
    assert (cache.images == 40).all()
    assert cache.subject.tolist() == [0, 0, 1]
    assert cache.frame.tolist() == [0, 3, 5]
    rows = [(metadata("1"), 0), (metadata("1"), 3), (metadata("2"), 5)]
    expected = [rit_eyes.gaze_from_angles(m["gaze_angle_az"][f], m["gaze_angle_el"][f]) for m, f in rows]
    np.testing.assert_allclose(cache.gaze, expected, atol=1e-6)
    assert cache.masks["glasses"].tolist() == [m["glasses"][f] == 1 for m, f in rows]
    assert cache.masks["camera_below"].tolist() == [m["camera_3d_center"][f][2] < 0 for m, f in rows]
