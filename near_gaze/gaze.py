"""The one gaze convention that every dataset adapter, model, and metric shares.

A gaze direction is a unit vector in the head frame: +x toward the subject's left, +y up, +z forward.
This is the Project Aria Central Pupil Frame. Arrays have shape [..., 3].

Every function accepts NumPy arrays or torch tensors and returns the same kind.
"""

import numpy as np
import torch


def _xp(a):
    return torch if isinstance(a, torch.Tensor) else np


def _normalize(v):
    return v / ((v * v).sum(-1, keepdims=True) ** 0.5)


def from_yaw_pitch(yaw, pitch):
    """Angles in radians to unit vectors. Positive yaw looks to the subject's left, positive pitch looks up."""
    xp = _xp(yaw)
    return xp.stack([xp.cos(pitch) * xp.sin(yaw), xp.sin(pitch), xp.cos(pitch) * xp.cos(yaw)], -1)


def to_yaw_pitch(v):
    """Inverse of from_yaw_pitch. Returns (yaw, pitch) in radians."""
    xp = _xp(v)
    v = _normalize(v)
    return xp.arctan2(v[..., 0], v[..., 2]), xp.arcsin(v[..., 1])


def from_tangents(tan_yaw, tan_pitch):
    """Project Aria stores gaze as two angles whose tangents are x/z and y/z. Pass the tangents."""
    xp = _xp(tan_yaw)
    return _normalize(xp.stack([tan_yaw, tan_pitch, xp.ones_like(tan_yaw)], -1))


def mirror(v):
    """The gaze as seen after a left-right mirror of the eye image."""
    xp = _xp(v)
    return xp.stack([-v[..., 0], v[..., 1], v[..., 2]], -1)


def angular_error_deg(a, b):
    """Angle between two directions in degrees. Uses atan2 so that small angles keep their precision."""
    xp = _xp(a)
    a, b = _normalize(a), _normalize(b)
    cross = xp.stack(
        [
            a[..., 1] * b[..., 2] - a[..., 2] * b[..., 1],
            a[..., 2] * b[..., 0] - a[..., 0] * b[..., 2],
            a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0],
        ],
        -1,
    )
    sin = (cross * cross).sum(-1) ** 0.5
    cos = (a * b).sum(-1)
    return xp.arctan2(sin, cos) * (180.0 / np.pi)
