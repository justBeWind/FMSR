import argparse
from pathlib import Path

import lbs
import plot
import resultAnalyser


BASE_DIR = Path(__file__).resolve().parents[2]
RESULTS_DIR = BASE_DIR / "results"


def _parse_args():
    parser_ = argparse.ArgumentParser(
        description="Analyse free-mode baseline SRDR and draw epsilon curves."
    )
    parser_.add_argument(
        "--trans-mode",
        choices=[lbs.driving, lbs.bicycling],
        default=lbs.driving,
    )
    parser_.add_argument(
        "--areas",
        nargs="+",
        default=["centre", "suburb"],
        choices=["centre", "suburb"],
    )
    parser_.add_argument(
        "--methods",
        nargs="+",
        default=["fmsr", "standard_geoi", "sageo"],
        choices=["fmsr", "standard_geoi", "sageo"],
    )
    parser_.add_argument("--eps-start", type=int, default=0)
    parser_.add_argument("--eps-end", type=int, default=20)
    parser_.add_argument("--eps-step", type=int, default=2)
    parser_.add_argument("--k", type=int, default=1)
    parser_.add_argument("--pois-min", type=int, default=10)
    parser_.add_argument("--l-diversity", type=int, default=10)
    parser_.add_argument(
        "--fmsr-source",
        choices=["legacy", "baseline"],
        default="legacy",
        help="Use legacy FMSR result files for strict alignment with old figures, or baseline files from testBaselineDriving.py.",
    )
    parser_.add_argument(
        "--legacy-max-rows",
        type=int,
        default=200,
        help="When fmsr-source=legacy, use only the first N rows per file for consistent sample size.",
    )
    parser_.add_argument("--strict", action="store_true")
    return parser_.parse_args()


def _method_label(method):
    mapping = {
        "fmsr": "FMSR",
        "standard_geoi": "Standard Geo-I",
        "sageo": "Semantic-Adaptive Geo-I",
    }
    return mapping[method]


def _method_color(method):
    mapping = {
        "fmsr": "red",
        "standard_geoi": "blue",
        "sageo": "green",
    }
    return mapping[method]


def _files_for(area, method, epsilons, k, pois_min, l_diversity, fmsr_source, trans_mode):
    files = []
    for epsilon in epsilons:
        if method == "fmsr" and fmsr_source == "legacy":
            file_path = RESULTS_DIR / (
                f"guangzhou_{area}_pois_pairs_k={k}_epsilon={epsilon}"
                f"_poisMin={pois_min}_l={l_diversity}_{trans_mode}_results.txt"
            )
        else:
            file_path = RESULTS_DIR / (
                f"{trans_mode}_baseline_{method}_guangzhou_{area}_k={k}_epsilon={epsilon}"
                f"_poisMin={pois_min}_l={l_diversity}_results.txt"
            )
        files.append(file_path)
    return files


def main():
    args = _parse_args()
    epsilons = list(range(args.eps_start, args.eps_end + 1, args.eps_step))

    for area in args.areas:
        srdr_series = []
        labels = []
        colors = []
        for method in args.methods:
            files = _files_for(
                area,
                method,
                epsilons,
                args.k,
                args.pois_min,
                args.l_diversity,
                args.fmsr_source,
                args.trans_mode,
            )
            missing = [str(file_path) for file_path in files if not file_path.exists()]
            if missing:
                message = (
                    f"Missing {len(missing)} files for method={method}, area={area}. "
                    f"First missing: {missing[0]}"
                )
                if args.strict:
                    raise FileNotFoundError(message)
                print(f"[warn] {message}. Skip method.")
                continue
            max_rows_per_file = (
                args.legacy_max_rows
                if method == "fmsr" and args.fmsr_source == "legacy"
                else None
            )
            srdr = resultAnalyser.analyse_srdr_only(
                [str(file_path) for file_path in files],
                max_rows_per_file=max_rows_per_file,
            )
            srdr_series.append(srdr)
            labels.append(_method_label(method))
            colors.append(_method_color(method))

        if not srdr_series:
            print(f"[warn] area={area} has no plottable methods.")
            continue
        print(f"[info] area={area} epsilons={epsilons}")
        for label, series in zip(labels, srdr_series):
            print(f"[info] {label}: {series}")
        plot.draw_srdr_epsilon_comparison(
            srdr_series=srdr_series,
            epsilons=epsilons,
            labels=labels,
            colors=colors,
            area=area,
            transMode=args.trans_mode,
        )


if __name__ == "__main__":
    main()
