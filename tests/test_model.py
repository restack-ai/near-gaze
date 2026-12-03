import torch

from near_gaze import gaze
from near_gaze.model import GazeNet, combine, parameter_count


def make_model():
    torch.manual_seed(0)
    return GazeNet().eval()


def eyes(b=3, n=2, side=32):
    return torch.rand(b, n, side, side, generator=torch.Generator().manual_seed(1))


@torch.no_grad()
def test_each_slot_gets_a_unit_vector():
    out = make_model()(eyes(), (False, True))
    assert out.shape == (3, 2, 3)
    torch.testing.assert_close(out.norm(dim=-1), torch.ones(3, 2))


@torch.no_grad()
def test_a_mirrored_slot_reports_the_mirror_of_its_raw_prediction():
    model, x = make_model(), eyes()
    raw = model(x, (False, False))
    out = model(x, (False, True))
    torch.testing.assert_close(out[:, 0], raw[:, 0])
    torch.testing.assert_close(out[:, 1], gaze.mirror(raw[:, 1]))


@torch.no_grad()
def test_slots_are_predicted_independently_so_single_eye_and_binocular_agree():
    model, x = make_model(), eyes()
    pair = model(x, (False, True))
    torch.testing.assert_close(pair[:, 0], model(x[:, :1], (False,))[:, 0])
    torch.testing.assert_close(pair[:, 1], model(x[:, 1:], (True,))[:, 0])


def test_sample_prediction_is_the_normalized_mean_of_the_eyes():
    per_eye = torch.tensor([[[1.0, 0.0, 0.0], [0.0, 1.0, 0.0]], [[0.0, 0.0, 1.0], [0.0, 0.0, 1.0]]])
    s = 0.5**0.5
    torch.testing.assert_close(combine(per_eye), torch.tensor([[s, s, 0.0], [0.0, 0.0, 1.0]]))


def test_parameter_count_is_resnet18_with_a_one_channel_stem_and_a_vector_head():
    # torchvision's ResNet-18 has 11,689,512 parameters. The stem loses 2 of 3 input channels
    # (-2 * 64 * 7 * 7) and the 1000-way classifier becomes a 3-way head (-512 * 997 - 997).
    assert parameter_count(GazeNet()) == 11_689_512 - 2 * 64 * 49 - 512 * 997 - 997
