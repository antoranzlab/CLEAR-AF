"""Command-line interface for CLEAR-AF.

Usage
-----
    clearaf --ms MS.tiff --af AF.tiff --out-ts TS.tiff --out-qc QC.tiff
    clearaf --help
"""

import argparse

from . import __version__
from .AutofluorescenceSubtraction import autofluorescence_subtraction


def build_parser():
    parser = argparse.ArgumentParser(
        prog="clearaf",
        description="CLEAR-AF: adaptive per-pixel autofluorescence subtraction "
                    "for cyclic multiplexed immunofluorescence (cMIF).",
    )
    parser.add_argument("--ms", required=True, metavar="PATH",
                        help="Mixed-signal image (.tiff) to be corrected.")
    parser.add_argument("--af", required=True, metavar="PATH",
                        help="Autofluorescence reference / baseline image (.tiff).")
    parser.add_argument("--out-ts", required=True, metavar="PATH",
                        help="Output path for the AF-corrected true-signal image (.tiff).")
    parser.add_argument("--out-qc", required=True, metavar="PATH",
                        help="Output path for the RGB QC overlay of TS, AF and MS (.tiff).")
    parser.add_argument("--medoids", default=None, metavar="PATH",
                        help="Optional CSV with custom reference medoids. "
                             "Defaults to the medoids bundled with the package.")
    parser.add_argument("--version", action="version",
                        version=f"%(prog)s {__version__}")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)

    tmp_th, assigned_class, distances = autofluorescence_subtraction(
        input_path_MS=args.ms,
        input_path_AF=args.af,
        output_path_TS=args.out_ts,
        output_path_QC=args.out_qc,
        input_path_medoids=args.medoids,
    )

    print("CLEAR-AF finished.")
    print(f"  AF-TS threshold (phi_th): {tmp_th}")
    print(f"  Assigned class:           {assigned_class}")
    print(f"  Distances to medoids:     {distances}")
    print(f"  TS image written to:      {args.out_ts}")
    print(f"  QC overlay written to:    {args.out_qc}")


if __name__ == "__main__":
    main()
