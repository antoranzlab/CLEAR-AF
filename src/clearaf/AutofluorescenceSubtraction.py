"""The CLEAR-AF autofluorescence subtraction function."""

import os
import sys
import numpy as np
import tifffile
import pandas as pd
from importlib.resources import files
from sklearn.mixture import GaussianMixture
from scipy.stats import norm
from fastdtw import fastdtw
from scipy.ndimage import uniform_filter1d
from sklearn.preprocessing import normalize
    
from sklearn.metrics import mutual_info_score
from skimage.metrics import structural_similarity as ssim

from clearaf.utils import * 

def _load_default_medoids():
    """Load the medoid_series.csv bundled inside the package.
    
    Output
    ------
    medoid_series : pd dataframe
    
    """
    resource = files("clearaf").joinpath("medoid_series.csv")
    with resource.open("r") as f:
        return pd.read_csv(f)

def autofluorescence_subtraction(input_path_MS, input_path_AF, output_path_TS, output_path_QC, input_path_medoids = None):
    """Adaptive per-pixel autofluorescence subtraction (CLEAR-AF).
    Estimates the true signal (TS) of a mixed-signal (MS) image by removing its
    autofluorescent (AF) component. Each pixel is represented in the AF--MS
    intensity space and mapped to polar coordinates (ρ, φ). The query image's φ
    distribution is matched against two reference medoids to assign it to the
    unimodal case (no/low TS prevalence, modelled as a single Gaussian) or the
    bimodal case (high TS prevalence, modelled as a two-component Gaussian
    mixture). The class-specific AF--TS threshold is then used to reconstruct
    the AF component (AF') and estimate TS = MS - AF'.
    Input
    -----
    input_path_MS : str
        Path to the mixed-signal image (.tiff) to be corrected.
    input_path_AF : str
        Path to the AF reference / baseline image (.tiff).
    output_path_TS : str
        Path where the AFS-corrected true-signal image (.tiff) is written.
    output_path_QC : str
        Path where an RGB overlay (.tiff) of TS, AF and MS is written for
        quality control.
    input_path_medoids : str, optional
        Path to a CSV holding the two cluster medoids (reference φ-distribution
        templates) used to classify the query image. If ``None`` (default), the
        medoids bundled with the package are used.
    Output
    ------
    tmp_th : float
        The AF--TS cut-off threshold (φ_th) applied to the φ image. For the
        bimodal case it is the intersection of the two fitted Gaussians; for
        the unimodal case it is the one-sided 95% cut-off (mean + ~2 SD).
    assigned_class : int
        The case assigned to the φ distribution: the one-distribution
        (unimodal) or two-distribution (bimodal) class.
    distances : tuple of float
        Distances from the query φ distribution to each of the two medoids,
        used for the class assignment.
    """

    if input_path_medoids is None:
        medoid_series = _load_default_medoids()          # bundled default
        print(f"### using default medoids ###")
    else:
        medoid_series = pd.read_csv(input_path_medoids)  # user override
        print(f"### input path medoids: {input_path_medoids} ###")

    print(f"### input path MS: {input_path_MS} ###")
    print(f"### input path AF: {input_path_AF} ###")
    print(f"### output path TS: {output_path_TS} ###")
    print(f"### output path QC: {output_path_QC} ###")

    output_dir_TS = os.path.dirname(output_path_TS)
    if output_dir_TS and not os.path.exists(output_dir_TS):
        print(f"### creating folder: {output_dir_TS} ###")
        os.makedirs(output_dir_TS, exist_ok=True)

    output_dir_QC = os.path.dirname(output_path_QC)
    if output_dir_QC and not os.path.exists(output_dir_QC):
        print(f"### creating folder: {output_dir_QC} ###")
        os.makedirs(output_dir_QC, exist_ok=True)
        
    tmp_ms = tifffile.imread(input_path_MS)
    tmp_af = tifffile.imread(input_path_AF)
    
    tmp_ms, tmp_af = pad_to_match(tmp_ms, tmp_af)

    tmp_mask = (tmp_ms > 0) & (tmp_af > 0)
    
    image_fi = np.arctan2(tmp_ms, tmp_af)
    image_fi[np.isnan(image_fi)] = 0
    
    image_fi_foreground = image_fi[tmp_mask]

    smoothed_fi = uniform_filter1d(image_fi_foreground, size=5)
    # Use the same binning as medoid columns
    bins = medoid_series.columns[1:].astype(float).values  # skip the 'class' column
    hist, _ = np.histogram(smoothed_fi, bins=bins, density=True)

    hist = 100*hist/np.sum(hist)  # L1 norm
    
    distances = {}
    
    for _, row in medoid_series.iterrows():
        label = row['class']
        medoid = row.iloc[1:].astype(float).values
        d, _ = fastdtw(hist, medoid, dist=lambda x, y: np.abs(x - y))  # L1 fastDTW
        distances[label] = d
    
    assigned_class = min(distances, key=distances.get)
    print("Assigned class:", assigned_class)
    print("FastDTW distances:", distances)
    
    if assigned_class == 'one_component':
        tmp_th = image_fi_foreground.mean() + 2 * image_fi_foreground.std()
        if tmp_th > 1.57:
            assigned_class = 'two_components'
    
    if assigned_class == 'two_components':
        N = 100_000  
        np.random.seed(1234)
        if len(image_fi_foreground) > N:
            sampled_data = np.random.choice(image_fi_foreground, N, replace=False)
        else:
            sampled_data = image_fi_foreground
    
        sampled_data = sampled_data.reshape(-1, 1)
        
        gmm = GaussianMixture(n_components=2, covariance_type='full', random_state=1234)
        gmm.fit(sampled_data)
        
        # Extract parameters
        means = gmm.means_.flatten()
        sds = np.sqrt([gmm.covariances_[i][0][0] for i in range(2)])
        props = gmm.weights_
        
        # Create x-axis for density plot
        x_vals = np.linspace(sampled_data.min(), sampled_data.max(), 1000)
        
        # Compute individual component densities
        dens_1 = props[0] * norm.pdf(x_vals, loc=means[0], scale=sds[0])
        dens_2 = props[1] * norm.pdf(x_vals, loc=means[1], scale=sds[1])
        # dens_sum = dens_1 + dens_2
        
        # Find point of maximum overlap (min |dens1 - dens2|, or max sigma/delta)
        delta = np.abs(dens_1 - dens_2)
        sigma = dens_1 + dens_2
        ratio = np.divide(sigma, delta, out=np.zeros_like(sigma), where=delta != 0)
        
        # Find intersection threshold
        max_ratio_idx = np.argmax(ratio[x_vals > min(means)]) + (1000 - len(ratio[x_vals > min(means)]))
        tmp_th = x_vals[max_ratio_idx]

    ssim_val, ssim_map = ssim(range_x1_q(tmp_ms,0.99), range_x1_q(tmp_af,0.99), data_range=1, full=True)

    image_fi[(image_fi > tmp_th) & (tmp_mask == 1)] = np.median(image_fi_foreground[(image_fi_foreground <= tmp_th)])
    
    tmp_subtraction = tmp_af * np.tan(image_fi)
    
    tmp_ts = tmp_ms - tmp_subtraction
    tmp_ts[tmp_ts < 0] = 0
    tmp_ts[image_fi == 0] = 0
    tmp_ts *= tmp_mask
    tmp_ts[np.isnan(tmp_ts)] = 0
    
    tmp_ts[ssim_map >= 0.9] = 0

    tmp_ts = tmp_ts.round().astype(np.uint16)
    tmp_ts[np.isnan(tmp_ts)] = 0
    tifffile.imwrite(output_path_TS, tmp_ts, photometric='minisblack', compression='lzma') # compression='lzw'
    
    # Save the QC image
    tmp_ms *= tmp_mask
    tmp_af *= tmp_mask
    tmp_q = 1 - 1e-02
    tmp_qc = np.dstack([
        range_x1_q_mask(tmp_ts, tmp_mask, tmp_q), 
        range_x1_q(tmp_af, tmp_q), 
        range_x1_q(tmp_ms, tmp_q)
    ])
    tmp_qc[tmp_qc<0] = 0
    tmp_qc[np.isnan(tmp_qc)] = 0
    tmp_qc = ((2**8-1)*tmp_qc).round().astype(np.uint8)
    tifffile.imwrite(output_path_QC, tmp_qc, photometric='rgb', compression='lzma')
    return (tmp_th, assigned_class, distances)
