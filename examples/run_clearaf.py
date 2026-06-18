"""Example: run CLEAR-AF autofluorescence subtraction on a single MS/AF pair.

Usage
-----
1. Install the package (from the project root):
       pip install -e .
2. Edit the paths below to point to your own files.
3. Run:
       python examples/run_clearaf.py
"""

from clearaf import autofluorescence_subtraction

# --- Inputs -----------------------------------------------------------------
# Mixed-signal image to be corrected (the stained marker channel).
INPUT_PATH_MS = "output_registration/BM_R02_V01_BENCHMARK/BM_R02_V01_BENCHMARK_FITC.tiff"

# Autofluorescence reference / baseline image (unstained channel).
INPUT_PATH_AF = "output_registration/BM_R01_V01_BENCHMARK/BM_R01_V01_BENCHMARK_FITC.tiff"

# --- Outputs ----------------------------------------------------------------
# AFS-corrected true-signal image.
OUTPUT_PATH_TS = "output_AFS_images/BM_R02_V01_BENCHMARK/BM_R02_V01_BENCHMARK_FITC.tiff"

# RGB QC overlay of TS, AF and MS.
OUTPUT_PATH_QC = "output_AFS_QC/BM_R02_V01_BENCHMARK_FITC.tiff"

# --- Optional ---------------------------------------------------------------
# Reference medoids (the φ-distribution templates). Leave as None to use the
# medoids bundled with the package, or set a path to override them.
INPUT_PATH_MEDOIDS = None


def main():
    tmp_th, assigned_class, distances = autofluorescence_subtraction(
        input_path_MS=INPUT_PATH_MS,
        input_path_AF=INPUT_PATH_AF,
        output_path_TS=OUTPUT_PATH_TS,
        output_path_QC=OUTPUT_PATH_QC,
        input_path_medoids=INPUT_PATH_MEDOIDS,
    )

    print("CLEAR-AF finished.")
    print(f"  AF-TS threshold (phi_th): {tmp_th}")
    print(f"  Assigned class:           {assigned_class}")
    print(f"  Distances to medoids:     {distances}")
    print(f"  TS image written to:      {OUTPUT_PATH_TS}")
    print(f"  QC overlay written to:    {OUTPUT_PATH_QC}")


if __name__ == "__main__":
    main()
