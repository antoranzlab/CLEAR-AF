"""Tests for output path handling. Run with: pytest"""

import numpy as np
import pytest
import tifffile

from clearaf import autofluorescence_subtraction


@pytest.mark.parametrize("folder", ["", "output/"])
def test_output_path_with_and_without_folder(tmp_path, monkeypatch, folder):
    monkeypatch.chdir(tmp_path)
    rng = np.random.default_rng(0)
    af = rng.gamma(2, 200, (128, 128))
    ms = af * 1.1
    ms[20:60, 20:60] += 3000
    tifffile.imwrite("AF.tiff", af.astype(np.uint16))
    tifffile.imwrite("MS.tiff", ms.astype(np.uint16))

    autofluorescence_subtraction("MS.tiff", "AF.tiff", f"{folder}TS.tiff", f"{folder}QC.tiff")

    assert (tmp_path / folder / "TS.tiff").exists()
    assert (tmp_path / folder / "QC.tiff").exists()
