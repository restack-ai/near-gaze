"""The supervised baseline: one ResNet-18 shared by every eye slot, with a per-eye gaze head.

Each eye slot is predicted on its own, so a model trained on single-eye images runs unchanged on
binocular pairs, and the other way round.

The head outputs a 3-vector that is normalized, not yaw and pitch. Yaw and pitch are periodic, so one
direction has several encodings. With a yaw/pitch head, a toy run fit 10% of its training rows between
two encodings, with errors near 100 degrees.
"""

import torch
import torchvision
from torch import nn

from near_gaze import gaze


class GazeNet(nn.Module):
    def __init__(self):
        super().__init__()
        self.net = torchvision.models.resnet18()
        self.net.conv1 = nn.Conv2d(1, 64, kernel_size=7, stride=2, padding=3, bias=False)
        self.net.fc = nn.Linear(self.net.fc.in_features, 3)

    def forward(self, images: torch.Tensor, mirrored: tuple[bool, ...]) -> torch.Tensor:
        """images: float [B, eyes, H, W] in [0, 1]. Returns per-eye unit gaze vectors [B, eyes, 3] in the head frame."""
        b, eyes, h, w = images.shape
        x = images.reshape(b * eyes, 1, h, w)
        x = (x - x.mean((2, 3), keepdim=True)) / (x.std((2, 3), keepdim=True) + 1e-3)
        out = self.net(x.contiguous(memory_format=torch.channels_last)).float().reshape(b, eyes, 3)
        v = nn.functional.normalize(out, dim=-1)
        flip = torch.tensor(mirrored, device=v.device)[:, None]
        return torch.where(flip, gaze.mirror(v), v)


def combine(per_eye: torch.Tensor) -> torch.Tensor:
    """The sample prediction: the normalized mean of the per-eye vectors [B, eyes, 3] -> [B, 3]."""
    return nn.functional.normalize(per_eye.mean(1), dim=-1)


def parameter_count(model: nn.Module) -> int:
    return sum(p.numel() for p in model.parameters())
