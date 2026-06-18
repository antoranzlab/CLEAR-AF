"""Minimal tests for clearaf.utils. Run with: pytest"""

import numpy as np

from clearaf.utils import range_x1_q, range_x1_q_mask, pad_to_match


def test_range_x1_q_scales_to_unit_interval():
    x = np.arange(0, 100, dtype=float)  # 99 strictly positive values
    out = range_x1_q(x, 0.99)
    assert out.min() >= 0.0
    assert out.max() <= 1.0


def test_range_x1_q_returns_unchanged_when_too_few_positive():
    x = np.array([0.0, 0.0, 1.0, 2.0, 3.0])  # only 3 positive (<= 10)
    out = range_x1_q(x, 0.99)
    assert np.array_equal(out, x)


def test_range_x1_q_mask_uses_mask_for_quantiles():
    x = np.arange(0, 100, dtype=float)
    y = np.ones_like(x)  # whole array is "in mask"
    out = range_x1_q_mask(x, y, 0.99)
    assert out.min() >= 0.0
    assert out.max() <= 1.0


def test_pad_to_match_makes_shapes_equal():
    a = np.zeros((10, 8))
    b = np.zeros((6, 12))
    a2, b2 = pad_to_match(a, b)
    assert a2.shape == b2.shape == (10, 12)
