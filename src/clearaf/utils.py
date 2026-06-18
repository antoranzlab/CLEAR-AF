"""Utility functions for the CLEAR-AF autofluorescence subtraction pipeline."""

import numpy as np


def range_x1_q(x, q):
    """Quantile-based min-max normalisation of an array to ``[0, 1]``.

    Input
    -----
    x : numpy.ndarray
        Input array to be rescaled (e.g. a single-channel image).
    q : float
        Upper quantile in ``[0, 1]`` defining the saturation point, e.g.
        ``0.99``. 
        ``q`` is expected to be ``>= 0.5``. 
        The lower bound is taken as the ``1 - q`` quantile.

    Output
    ------
    x : numpy.ndarray
        Array rescaled to ``[0, 1]``. If fewer than 11 strictly positive
        values are present, ``x`` is returned unchanged.

    """
    x_positive = x[x > 0]
    if len(x_positive) > 10:
        tmp_q_high = np.quantile(x_positive, q)
        tmp_q_min = np.quantile(x_positive, 1 - q)
        x = (x - tmp_q_min) / (tmp_q_high - tmp_q_min)
        x[x > 1] = 1
        x[x < 0] = 0
    return x


def range_x1_q_mask(x, y, q):
    """Masked variant of :func:`range_x1_q`.

    Behaves like :func:`range_x1_q`, but the normalisation quantiles are
    estimated from the entries of ``x`` selected by a separate mask ``y``
    (positions where ``y > 0``) rather than from ``x``'s own positive
    values. The resulting transform is then applied to the whole of ``x``.


    Input
    -----
    x : numpy.ndarray
        Input array to be rescaled (e.g. a single-channel image).
    y : numpy.ndarray
        Mask array broadcastable to / indexable against ``x``. Positions
        where ``y > 0`` define the pixels used to estimate the quantiles.
    q : float
        Upper quantile in ``[0, 1]`` defining the saturation point, e.g.
        ``0.99``. 
        ``q`` is expected to be ``>= 0.5``. 
        The lower bound is taken as the ``1 - q`` quantile.

    Output
    ------
    x : numpy.ndarray
        Array rescaled to ``[0, 1]``. If fewer than 11 values fall inside
        the mask, ``x`` is returned unchanged.

    """
    x_positive = x[y > 0]
    if len(x_positive) > 10:
        tmp_q_high = np.quantile(x_positive, q)
        tmp_q_min = np.quantile(x_positive, 1 - q)
        x = (x - tmp_q_min) / (tmp_q_high - tmp_q_min)
        x[x > 1] = 1
        x[x < 0] = 0
    return x


def pad_to_match(a, b):
    """Zero-pad the smaller of two 2-D arrays so both share the same shape.

    Each axis is handled independently: whichever array is shorter along an
    axis is padded with zeros at its trailing edge until both arrays have 
    the same number of rows and columns. The output shape is for both a, b:
    ``(max(rows_a, rows_b), max(cols_a, cols_b))`` 
    

    Input
    -----
    a, b : numpy.ndarray
        Two 2-D arrays to be aligned.

    Output
    ------
    a, b : tuple of numpy.ndarray
        ``(a, b)`` after padding, with an identical shape.

    """
    # Pad columns (axis=1)
    if a.shape[1] > b.shape[1]:
        pad_width = a.shape[1] - b.shape[1]
        b = np.pad(b, ((0, 0), (0, pad_width)), mode='constant', constant_values=0)
    elif b.shape[1] > a.shape[1]:
        pad_width = b.shape[1] - a.shape[1]
        a = np.pad(a, ((0, 0), (0, pad_width)), mode='constant', constant_values=0)

    # Pad rows (axis=0)
    if a.shape[0] > b.shape[0]:
        pad_height = a.shape[0] - b.shape[0]
        b = np.pad(b, ((0, pad_height), (0, 0)), mode='constant', constant_values=0)
    elif b.shape[0] > a.shape[0]:
        pad_height = b.shape[0] - a.shape[0]
        a = np.pad(a, ((0, pad_height), (0, 0)), mode='constant', constant_values=0)

    return a, b
