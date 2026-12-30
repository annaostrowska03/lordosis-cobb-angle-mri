import numpy as np
import pytest

from lordosis.geometry import fit_line, line_angle_deg


@pytest.mark.parametrize("degrees", [0, 10, 45, 60, 89.5, 90])
def test_angle_between_horizontal_and_rotated_line(degrees):
    t = np.radians(degrees)
    rotated = ((0, 0), (np.cos(t), np.sin(t)))
    assert line_angle_deg(((0, 0), (1, 0)), rotated) == pytest.approx(degrees)


def test_angle_ignores_point_order_and_position():
    a = ((10, 10), (30, 20))
    b = ((100, 50), (120, 90))
    expected = line_angle_deg(a, b)
    assert line_angle_deg(a[::-1], b) == pytest.approx(expected)
    assert line_angle_deg(b, a[::-1]) == pytest.approx(expected)
    assert 0 <= expected <= 90


def test_angle_rejects_degenerate_line():
    with pytest.raises(ValueError):
        line_angle_deg(((1, 1), (1, 1)), ((0, 0), (1, 0)))


def test_fit_line_recovers_direction_and_span():
    rng = np.random.default_rng(0)
    x = np.linspace(0, 40, 50)
    points = np.c_[x, 0.5 * x + 3 + rng.normal(0, 0.2, x.size)]
    line = fit_line(points)
    assert line_angle_deg(line, ((0, 3), (40, 23))) < 1
    assert abs(line[1][0] - line[0][0]) == pytest.approx(40, abs=1)
