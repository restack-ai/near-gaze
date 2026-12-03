"""Is the gaze shipped with public Aria recordings the output of the public Aria gaze model?

Runs the public model (social_eyes_uncertainty_v1) on every camera-et frame of three public sample
recordings and compares it with the MPS gaze CSV at the same timestamp, once with the repo's
per-eye min-max normalization and once with a fixed x/255 scale. On the MPS sample it also settles
which half of the combined eye frame each ET camera produced, measures the gap to the newer MPS
model, and checks the Aria yaw/pitch to unit-vector conversion against projectaria_tools.
CPU only. Reads the Phase 0 downloads, writes runs/aria-sample/check.json.

Run from the repo root with the separate Aria environment (it has projectaria-tools):
  /data/near-gaze/venv-aria/bin/python -I scripts/aria_sample_check.py

The model below re-implements the repo's network so that the weights load with weights_only=True
and none of the downloaded repo's code runs.
"""

import csv
import hashlib
import json
import os
import sys
from collections import OrderedDict
from datetime import timedelta
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from projectaria_tools.core import data_provider, mps

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from near_gaze import gaze  # noqa: E402

WEIGHTS = ROOT / (
    "data/_phase0/aria-et-model/repo/projectaria_eyetracking/inference/model/"
    "pretrained_weights/social_eyes_uncertainty_v1/weights.pth"
)
DATA = ROOT / "data/_phase0/aria-datasets/repos/projectaria_tools_gen1/data"
# name: (VRS, MPS gaze CSV in the pre-March-2024 schema)
RECORDINGS = {
    "mps_sample": (DATA / "mps_sample/sample.vrs", DATA / "mps_sample/eye_gaze/generalized_eye_gaze.csv"),
    "aea_test": (
        DATA / "aria_everyday_activities_test_data/recording.vrs",
        DATA / "aria_everyday_activities_test_data/mps/eye_gaze/general_eye_gaze.csv",
    ),
    "adt_test": (
        DATA / "aria_digital_twin_test_data/video.vrs",
        DATA / "aria_digital_twin_test_data/mps/eye_gaze/general_eye_gaze.csv",
    ),
}
VERGENCE_CSV = DATA / "mps_sample/eye_gaze_vergence/generalized_gaze.csv"
OUT = ROOT / "runs/aria-sample/check.json"

# Nominal eye position for the left/right check, as the MPS vergence CSV gives it: x = +-31.5 mm in
# CPF, where +x is the wearer's left.
EYE_X = 0.0315


class Bottleneck(nn.Module):
    def __init__(self, inplanes, planes, stride=1, downsample=None):
        super().__init__()
        self.conv1 = nn.Conv2d(inplanes, planes, 1, bias=False)
        self.bn1 = nn.BatchNorm2d(planes)
        self.conv2 = nn.Conv2d(planes, planes, 3, stride, 1, bias=False)
        self.bn2 = nn.BatchNorm2d(planes)
        self.conv3 = nn.Conv2d(planes, planes * 4, 1, bias=False)
        self.bn3 = nn.BatchNorm2d(planes * 4)
        self.downsample = downsample

    def forward(self, x):
        identity = x if self.downsample is None else self.downsample(x)
        out = F.relu(self.bn1(self.conv1(x)))
        out = F.relu(self.bn2(self.conv2(out)))
        return F.relu(self.bn3(self.conv3(out)) + identity)


class Backbone(nn.Module):
    def __init__(self, stages=((32, 1, 1), (64, 2, 2), (128, 1, 2), (128, 2, 2))):
        super().__init__()
        self.conv1 = nn.Conv2d(1, 64, 7, 2, 3, bias=False)
        self.bn1 = nn.BatchNorm2d(64)
        layers, inplanes = OrderedDict(), 64
        for i, (planes, blocks, stride) in enumerate(stages):
            down = None
            if stride != 1 or inplanes != planes * 4:
                down = nn.Sequential(nn.Conv2d(inplanes, planes * 4, 1, stride, bias=False), nn.BatchNorm2d(planes * 4))
            seq = [Bottleneck(inplanes, planes, stride, down)] + [Bottleneck(planes * 4, planes) for _ in range(1, blocks)]
            layers[f"layer{i + 1}"] = nn.Sequential(*seq)
            inplanes = planes * 4
        self.feature_extractor = nn.Sequential(layers)

    def forward(self, x):
        x = torch.cat((x[:, :1], x[:, 1:2]), 0)
        return self.feature_extractor(F.max_pool2d(F.relu(self.bn1(self.conv1(x))), 3, 2, 1))


class Head(nn.Module):
    def __init__(self, channels=512):
        super().__init__()
        self.fc_main = nn.Linear(2 * channels, 2)
        self.fc_upper = nn.Linear(2 * channels, 2)
        self.fc_lower = nn.Linear(2 * channels, 2)

    def forward(self, x):
        x = x.mean((2, 3))
        n = x.shape[0] // 2
        x = torch.cat((x[:n], x[n:]), 1)
        return torch.stack([self.fc_main(x), self.fc_lower(x), self.fc_upper(x)], 1)


class Model(nn.Module):
    def __init__(self):
        super().__init__()
        self.backbone = Backbone()
        self.head = Head()

    def forward(self, x):
        return self.head(self.backbone(x))


def load_model():
    model = Model().eval()
    with torch.serialization.safe_globals([(OrderedDict, "easydict.EasyDict")]):
        checkpoint = torch.load(WEIGHTS, map_location="cpu", weights_only=True)
    model.load_state_dict(checkpoint["model"], strict=True)
    return model


def read_et_frames(provider):
    """uint8 [N, 240, 640] combined eye frames and int64 [N] capture timestamps in microseconds."""
    stream = provider.get_stream_id_from_label("camera-et")
    frames, t_us = [], []
    for i in range(provider.get_num_data(stream)):
        image, record = provider.get_image_data_by_index(stream, i)
        frames.append(image.to_numpy_array())
        t_us.append(record.capture_timestamp_ns // 1000)
    return np.stack(frames), np.array(t_us, dtype=np.int64)


def minmax(x):
    """The repo's data.py: per-eye min-max to [-0.5, 0.5]."""
    lo, hi = x.amin((-2, -1), keepdim=True), x.amax((-2, -1), keepdim=True)
    return (x - lo) / (hi - lo) - 0.5


def fixed_255(x):
    """A fixed scale. With it the model reproduces the MPS CSV values."""
    return x / 255.0 - 0.5


def model_input(frames, normalize, left_half_first=True):
    """The repo's preprocess_image, batched: [N, 2, 240, 320], first half unflipped, second half mirrored."""
    assert frames.shape[1:] == (240, 640), frames.shape
    # The repo also applies torchvision Resize((240, 320)), which returns a 240x320 half unchanged.
    first, second = torch.from_numpy(frames).float().split(320, dim=-1)
    if not left_half_first:
        first, second = second, first
    return torch.stack([normalize(first), normalize(second).flip(-1)], 1)


def predict(model, x):
    """float64 [N, 3, 2]: (main, lower, upper) x (yaw, pitch), radians in CPF."""
    with torch.no_grad():
        return torch.cat([model(chunk) for chunk in x.split(16)]).double().numpy()


def read_gaze_csv(path):
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    cols = ("yaw_rads_cpf", "pitch_rads_cpf", "yaw_low_rads_cpf", "pitch_low_rads_cpf", "yaw_high_rads_cpf", "pitch_high_rads_cpf")
    t_us = np.array([int(r["tracking_timestamp_us"]) for r in rows], dtype=np.int64)
    values = np.array([[float(r[c]) for c in cols] for r in rows]).reshape(-1, 3, 2)
    return t_us, values


def exact_match(t_frames, t_labels):
    """Label row index for each frame, -1 where no label has the same microsecond."""
    row = {t: i for i, t in enumerate(t_labels.tolist())}
    return np.array([row.get(t, -1) for t in t_frames.tolist()])


def direction(yaw_pitch):
    """Aria (yaw, pitch) [..., 2] to the canonical unit vector: yaw = atan(x/z), pitch = atan(y/z)."""
    return gaze.from_tangents(np.tan(yaw_pitch[..., 0]), np.tan(yaw_pitch[..., 1]))


def error_stats(pred, label):
    err = gaze.angular_error_deg(direction(pred), direction(label))
    return {
        "frames": int(err.size),
        "median_deg": float(np.median(err)),
        "p95_deg": float(np.percentile(err, 95)),
        "max_deg": float(err.max()),
    }


def compare(model, vrs, csv_path):
    """Model against the CSV on every ET frame that has a CSV row with the same timestamp."""
    provider = data_provider.create_vrs_data_provider(str(vrs))
    frames, t_frames = read_et_frames(provider)
    t_labels, labels = read_gaze_csv(csv_path)
    row = exact_match(t_frames, t_labels)
    hit = row >= 0
    frames, t_frames, label = frames[hit], t_frames[hit], labels[row[hit]]
    repo = predict(model, model_input(frames, minmax))
    swapped = predict(model, model_input(frames, minmax, left_half_first=False))
    fixed = predict(model, model_input(frames, fixed_255))
    out = {
        "camera_et_left_serial": provider.get_device_calibration().get_camera_calib("camera-et-left").get_serial_number(),
        "et_frames": int(len(hit)),
        "csv_rows": len(t_labels),
        "frames_with_exact_timestamp_match": int(hit.sum()),
        "repo_preprocessing": error_stats(repo[:, 0], label[:, 0]),
        "repo_preprocessing_halves_swapped": error_stats(swapped[:, 0], label[:, 0]),
        "fixed_255": {
            **error_stats(fixed[:, 0], label[:, 0]),
            "max_abs_diff_rad": {k: float(np.abs(fixed[:, i] - label[:, i]).max()) for i, k in enumerate(("main", "lower", "upper"))},
            "share_of_csv_values_equal_at_6_decimals": float(np.mean(np.round(fixed, 6) == np.round(label, 6))),
        },
    }
    return out, frames, t_frames, label[:, 0], repo[:, 0], fixed[:, 0]


def eye_sides(vrs, frames, label):
    """Which half of the combined frame shows which eye, from where the pupil disappears.

    The factory calibration places each ET camera beside its eye. A pupil whose gaze points more than
    90 degrees away from its own camera faces away from it and cannot be seen. On those frames the
    half that shows that eye has no near-black pupil pixels, and the other half still has them.
    """
    calib = data_provider.create_vrs_data_provider(str(vrs)).get_device_calibration()
    T_cpf_device = calib.get_transform_device_cpf().inverse()
    g = direction(label)
    # Rows 60-200 and columns 30-290 leave out the dark band at the top edge and the dark corners.
    near_black = {
        "left_half": (frames[:, 60:200, 30:290] < 10).sum((1, 2)),
        "right_half": (frames[:, 60:200, 350:610] < 10).sum((1, 2)),
    }
    out = {}
    for name, eye_x in (("camera-et-left", EYE_X), ("camera-et-right", -EYE_X)):
        position = (T_cpf_device @ calib.get_camera_calib(name).get_transform_device_camera()).translation().ravel()
        to_camera = position - np.array([eye_x, 0.0, 0.0])
        angle = np.degrees(np.arccos(g @ to_camera / np.linalg.norm(to_camera)))
        away = angle > 90
        out[name] = {
            "position_in_cpf_m": np.round(position, 4).tolist(),
            "frames_where_its_eye_looks_away_from_it": np.flatnonzero(away).tolist(),
            "gaze_to_camera_angle_deg_on_those_frames": np.round(angle[away], 1).tolist(),
            **{
                f"median_near_black_px_{half}": {
                    "those_frames": float(np.median(count[away])) if away.any() else None,
                    "other_frames": float(np.median(count[~away])),
                }
                for half, count in near_black.items()
            },
        }
    return out


def vergence_model_gap(t_frames, pred):
    """The model against the newer (vergence) MPS model's combined gaze on the same frames."""
    us = timedelta(microseconds=1)
    newer = {e.tracking_timestamp // us: (e.yaw, e.pitch) for e in mps.read_eyegaze(str(VERGENCE_CSV))}
    hit = np.array([t in newer for t in t_frames.tolist()])
    label = np.array([newer[t] for t in t_frames[hit].tolist()])
    return error_stats(pred[hit], label)


def conversion_check(yaw_pitch):
    """The Aria columns through gaze.from_tangents, against projectaria_tools' own conversion."""
    v = direction(yaw_pitch)
    ref = np.stack([mps.get_eyegaze_point_at_depth(y, p, 1.0) for y, p in yaw_pitch.tolist()])
    return {
        "rows": len(yaw_pitch),
        "max_deg_vs_get_eyegaze_point_at_depth": float(gaze.angular_error_deg(v, ref).max()),
        "max_abs_yaw_roundtrip_rad": float(np.abs(np.arctan2(v[:, 0], v[:, 2]) - yaw_pitch[:, 0]).max()),
        "max_abs_pitch_roundtrip_rad": float(np.abs(np.arctan2(v[:, 1], v[:, 2]) - yaw_pitch[:, 1]).max()),
        "max_deg_if_misread_as_from_yaw_pitch": float(gaze.angular_error_deg(v, gaze.from_yaw_pitch(yaw_pitch[:, 0], yaw_pitch[:, 1])).max()),
        "x_sign_matches_yaw_sign": bool(np.all(np.sign(v[:, 0]) == np.sign(yaw_pitch[:, 0]))),
        "y_sign_matches_pitch_sign": bool(np.all(np.sign(v[:, 1]) == np.sign(yaw_pitch[:, 1]))),
    }


def main():
    model = load_model()
    result = {
        "weights_sha256": hashlib.sha256(WEIGHTS.read_bytes()).hexdigest(),
        "torch": torch.__version__,
        "recordings": {},
    }
    matched = {}
    for name, (vrs, csv_path) in RECORDINGS.items():
        result["recordings"][name], *matched[name] = compare(model, vrs, csv_path)
    frames, t_frames, label, repo, fixed = matched["mps_sample"]
    result["eye_sides_mps_sample"] = eye_sides(RECORDINGS["mps_sample"][0], frames, label)
    result["fixed_255_vs_newer_mps_model_mps_sample"] = vergence_model_gap(t_frames, fixed)
    result["conversion_mps_sample"] = conversion_check(label)
    print(json.dumps(result, indent=1))
    result["per_frame_mps_sample"] = [
        {"t_us": int(t), "csv": lab.tolist(), "repo_preprocessing": r.tolist(), "fixed_255": f.tolist()}
        for t, lab, r, f in zip(t_frames, label, repo, fixed)
    ]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    tmp = OUT.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(result, indent=1))
    os.replace(tmp, OUT)


if __name__ == "__main__":
    main()
