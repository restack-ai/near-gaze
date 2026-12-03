"""Angular error statistics for research.md section 5.

E<q>U<q> follows DistillGaze (arXiv 2604.02509, section 4.3): take the q-th percentile of each subject's
per-frame errors, then the q-th percentile of those values across subjects. Percentiles use NumPy's
default linear interpolation.
"""

import numpy as np

from near_gaze import gaze

FRAME_PERCENTILES = (50, 75, 95)
EU_PERCENTILES = (50, 75, 90)


def summarize(errors: np.ndarray, subjects: np.ndarray, masks: dict[str, np.ndarray]) -> dict[str, dict]:
    """errors: degrees [N]. subjects: subject name of each frame [N]. masks: name -> bool [N].

    Returns one summary per mask, computed on the frames that the mask selects.
    """
    return {name: summary(errors[mask], subjects[mask]) for name, mask in masks.items()}


def summary(errors: np.ndarray, subjects: np.ndarray) -> dict:
    """The statistics of one set of frames: errors in degrees [N], subject name of each frame [N]."""
    per_subject = {str(s): errors[subjects == s] for s in np.unique(subjects)}
    medians = {s: float(np.median(e)) for s, e in per_subject.items()}
    out = {"frames": len(errors), "subjects": len(per_subject), "frame_mean": float(errors.mean())}
    out |= {f"frame_p{q}": float(np.percentile(errors, q)) for q in FRAME_PERCENTILES}
    out |= {
        f"E{q}U{q}": float(np.percentile([np.percentile(e, q) for e in per_subject.values()], q))
        for q in EU_PERCENTILES
    }
    out |= {
        "subject_median_min": min(medians.values()),
        "subject_median_max": max(medians.values()),
        "subject_medians": medians,
    }
    return out


def yaw_pitch_deg(v: np.ndarray) -> np.ndarray:
    """Unit vectors [N, 3] to yaw and pitch in degrees [N, 2]."""
    return np.degrees(np.stack(gaze.to_yaw_pitch(v), -1))


def _group_means(a: np.ndarray, k: np.ndarray, n: int) -> np.ndarray:
    return np.stack([a[k == j].mean(0) for j in range(n)])


def _rms(a: np.ndarray) -> float:
    return float(np.sqrt((a**2).sum(-1).mean()))


def offsets(pred: np.ndarray, label: np.ndarray, subjects: np.ndarray) -> tuple[dict, dict[str, np.ndarray]]:
    """Splits the yaw/pitch residual pred - label into one offset over all frames, one offset per subject
    around it, and the scatter of frames around their subject's offset. The scatter splits again into a
    linear map shared by all subjects, which turns and scales the labeled yaw and pitch, and what is left.

    pred, label: unit vectors [N, 3]. subjects: [N]. In the statistics, global, subject, and scatter
    square-sum to the mean squared residual, and linear and left square-sum to scatter. `map` is the 2x2
    matrix with centred (pred yaw, pred pitch) = map @ centred (label yaw, label pitch) within each subject,
    and `r` the within-subject correlation of predicted with labeled yaw and of pitch.

    Also returns pred corrected three ways, as unit vectors [N, 3]: minus the global offset, minus each
    subject's offset, and mapped by a least-squares fit of the label on pred with a shared 2x2 matrix
    and an offset per subject.
    """
    names, k = np.unique(subjects, return_inverse=True)
    p, y = yaw_pitch_deg(pred), yaw_pitch_deg(label)
    d = p - y
    own = _group_means(d, k, len(names))
    g = d.mean(0)
    pc = p - _group_means(p, k, len(names))[k]
    yc = y - _group_means(y, k, len(names))[k]
    forward = np.linalg.lstsq(yc, pc, rcond=None)[0]
    stats = {
        "global_deg": g.tolist(),
        "rms_global_deg": _rms(g),
        "rms_subject_deg": _rms(own[k] - g),
        "rms_scatter_deg": _rms(d - own[k]),
        "rms_linear_deg": _rms(yc @ (forward - np.eye(2))),
        "rms_left_deg": _rms(pc - yc @ forward),
        "map": forward.T.tolist(),
        "r": ((pc * yc).sum(0) / np.sqrt((pc * pc).sum(0) * (yc * yc).sum(0))).tolist(),
        "subject_deg": {str(s): o.tolist() for s, o in zip(names, own)},
    }

    def vectors(yaw_pitch):
        yaw, pitch = np.radians(yaw_pitch).T
        return gaze.from_yaw_pitch(yaw, pitch)

    backward = np.linalg.lstsq(pc, yc, rcond=None)[0]
    corrected = {
        "minus_global": vectors(p - g),
        "minus_subject": vectors(p - own[k]),
        "minus_linear": vectors(y - yc + pc @ backward),
    }
    return stats, corrected
