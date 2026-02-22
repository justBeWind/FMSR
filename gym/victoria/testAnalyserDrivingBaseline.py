import argparse
from pathlib import Path

import lbs
import pandas as pd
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
        choices=[lbs.driving, lbs.bicycling, lbs.walking],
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
    parser_.add_argument(
        "--legacy-row-overrides",
        default="",
        help="Comma-separated per-point row overrides: area:epsilon:rows, e.g. centre:6:400",
    )
    parser_.add_argument(
        "--with-semantic-privacy",
        dest="with_semantic_privacy",
        action="store_true",
        default=True,
        help="Also calculate semantic re-identification rate and draw privacy curves.",
    )
    parser_.add_argument(
        "--without-semantic-privacy",
        dest="with_semantic_privacy",
        action="store_false",
        help="Disable semantic privacy analysis and only draw SRDR curves.",
    )
    parser_.add_argument(
        "--pairs-source",
        default="dataset/guangzhou_{area}_pois_pairs.csv",
        help="Pairs CSV path template, supports {area}.",
    )
    parser_.add_argument(
        "--poi-source",
        default="dataset/guangzhou_{area}_pois.shp",
        help="POI shp path template, supports {area}.",
    )
    parser_.add_argument(
        "--semantic-topk",
        type=int,
        default=3,
        help="Top-k semantic hit rate parameter when semantic privacy is enabled.",
    )
    parser_.add_argument(
        "--semantic-attack",
        choices=["bayes", "nearest"],
        default="bayes",
        help="Semantic attack model: nearest-POI inference or mechanism-aware Bayesian inference.",
    )
    parser_.add_argument(
        "--semantic-bayes-sageo-alpha",
        type=float,
        default=2.0,
        help="Bayesian attacker's assumed SAGEO alpha when metadata is missing.",
    )
    parser_.add_argument(
        "--semantic-bayes-sageo-beta",
        type=float,
        default=0.5,
        help="Bayesian attacker's assumed SAGEO beta when metadata is missing.",
    )
    parser_.add_argument(
        "--semantic-bayes-scope",
        choices=["open_world", "closed_world"],
        default="open_world",
        help="Bayesian candidate domain scope.",
    )
    parser_.add_argument(
        "--semantic-bayes-prior",
        choices=["population", "uniform", "empirical"],
        default="population",
        help="Prior mode for Bayesian attack.",
    )
    parser_.add_argument(
        "--semantic-bayes-open-world-size",
        type=int,
        default=5000,
        help="Open-world candidate OD size.",
    )
    parser_.add_argument(
        "--semantic-bayes-open-world-seed",
        type=int,
        default=2026,
        help="Open-world candidate sampling seed.",
    )
    parser_.add_argument(
        "--semantic-bayes-distance-decay-tau-km",
        type=float,
        default=None,
        help="Distance decay tau (km) for population prior. Default: auto median.",
    )
    parser_.add_argument(
        "--semantic-bayes-include-eval-pairs",
        dest="semantic_bayes_include_eval_pairs",
        action="store_true",
        default=True,
        help="Include evaluation OD pairs into open-world Bayesian candidate set.",
    )
    parser_.add_argument(
        "--no-semantic-bayes-include-eval-pairs",
        dest="semantic_bayes_include_eval_pairs",
        action="store_false",
        help="Exclude evaluation OD pairs from open-world Bayesian candidate set.",
    )
    parser_.add_argument(
        "--semantic-bayes-report-csv",
        default="",
        help="Optional CSV output path for SRDR/semantic metric table.",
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


def _parse_legacy_row_overrides(raw):
    overrides = {}
    if not raw:
        return overrides
    for item in raw.split(","):
        part = item.strip()
        if not part:
            continue
        pairs = part.split(":")
        if len(pairs) != 3:
            raise ValueError(
                f"Invalid override '{part}'. Expected format area:epsilon:rows"
            )
        area = pairs[0].strip()
        epsilon = int(pairs[1].strip())
        rows = int(pairs[2].strip())
        if rows <= 0:
            raise ValueError(f"Invalid rows in override '{part}'. rows must be > 0")
        overrides[(area, epsilon)] = rows
    return overrides


def _resolve_area_path(path_template, area):
    rendered = path_template.format(area=area)
    path = Path(rendered)
    if path.is_absolute():
        return path
    return BASE_DIR / path


def _resolve_output_path(path_text):
    path = Path(path_text)
    if path.is_absolute():
        return path
    return BASE_DIR / path


def main():
    args = _parse_args()
    epsilons = list(range(args.eps_start, args.eps_end + 1, args.eps_step))
    legacy_row_overrides = _parse_legacy_row_overrides(args.legacy_row_overrides)
    report_rows = []

    for area in args.areas:
        pairs_csv_path = _resolve_area_path(args.pairs_source, area)
        poi_shp_path = _resolve_area_path(args.poi_source, area)
        if args.with_semantic_privacy:
            missing_privacy_inputs = [
                str(path)
                for path in [pairs_csv_path, poi_shp_path]
                if not path.exists()
            ]
            if missing_privacy_inputs:
                message = (
                    f"Missing semantic privacy input files for area={area}. "
                    f"First missing: {missing_privacy_inputs[0]}"
                )
                if args.strict:
                    raise FileNotFoundError(message)
                print(f"[warn] {message}. Disable semantic privacy for this area.")
                with_semantic_privacy = False
            else:
                with_semantic_privacy = True
        else:
            with_semantic_privacy = False

        srdr_series = []
        ssr_series = []
        topk_series = []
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
            if method == "fmsr" and args.fmsr_source == "legacy":
                srdr = []
                ssr = []
                topk = []
                for epsilon, file_path in zip(epsilons, files):
                    max_rows_per_file = legacy_row_overrides.get(
                        (area, epsilon), args.legacy_max_rows
                    )
                    point = resultAnalyser.analyse_srdr_only(
                        [str(file_path)],
                        max_rows_per_file=max_rows_per_file,
                    )[0]
                    srdr.append(point)
                    if with_semantic_privacy:
                        if args.semantic_attack == "nearest":
                            privacy_point = resultAnalyser.analyse_semantic_reid_rate(
                                [str(file_path)],
                                str(pairs_csv_path),
                                str(poi_shp_path),
                                max_rows_per_file=max_rows_per_file,
                            )[0]
                            topk_point = resultAnalyser.analyse_semantic_topk_hit_rate(
                                [str(file_path)],
                                str(pairs_csv_path),
                                str(poi_shp_path),
                                topk=args.semantic_topk,
                                max_rows_per_file=max_rows_per_file,
                            )[0]
                        else:
                            privacy_point = resultAnalyser.analyse_semantic_bayes_hit_rate(
                                [str(file_path)],
                                str(pairs_csv_path),
                                str(poi_shp_path),
                                method=method,
                                topk=1,
                                max_rows_per_file=max_rows_per_file,
                                sageo_alpha=args.semantic_bayes_sageo_alpha,
                                sageo_beta=args.semantic_bayes_sageo_beta,
                                attack_scope=args.semantic_bayes_scope,
                                prior_mode=args.semantic_bayes_prior,
                                open_world_size=args.semantic_bayes_open_world_size,
                                open_world_seed=args.semantic_bayes_open_world_seed,
                                include_eval_pairs=args.semantic_bayes_include_eval_pairs,
                                distance_decay_tau_km=args.semantic_bayes_distance_decay_tau_km,
                            )[0]
                            topk_point = resultAnalyser.analyse_semantic_bayes_hit_rate(
                                [str(file_path)],
                                str(pairs_csv_path),
                                str(poi_shp_path),
                                method=method,
                                topk=args.semantic_topk,
                                max_rows_per_file=max_rows_per_file,
                                sageo_alpha=args.semantic_bayes_sageo_alpha,
                                sageo_beta=args.semantic_bayes_sageo_beta,
                                attack_scope=args.semantic_bayes_scope,
                                prior_mode=args.semantic_bayes_prior,
                                open_world_size=args.semantic_bayes_open_world_size,
                                open_world_seed=args.semantic_bayes_open_world_seed,
                                include_eval_pairs=args.semantic_bayes_include_eval_pairs,
                                distance_decay_tau_km=args.semantic_bayes_distance_decay_tau_km,
                            )[0]
                        ssr.append(privacy_point)
                        topk.append(topk_point)
            else:
                srdr = resultAnalyser.analyse_srdr_only(
                    [str(file_path) for file_path in files],
                    max_rows_per_file=None,
                )
                if with_semantic_privacy:
                    if args.semantic_attack == "nearest":
                        ssr = resultAnalyser.analyse_semantic_reid_rate(
                            [str(file_path) for file_path in files],
                            str(pairs_csv_path),
                            str(poi_shp_path),
                            max_rows_per_file=None,
                        )
                        topk = resultAnalyser.analyse_semantic_topk_hit_rate(
                            [str(file_path) for file_path in files],
                            str(pairs_csv_path),
                            str(poi_shp_path),
                            topk=args.semantic_topk,
                            max_rows_per_file=None,
                        )
                    else:
                        ssr = resultAnalyser.analyse_semantic_bayes_hit_rate(
                            [str(file_path) for file_path in files],
                            str(pairs_csv_path),
                            str(poi_shp_path),
                            method=method,
                            topk=1,
                            max_rows_per_file=None,
                            sageo_alpha=args.semantic_bayes_sageo_alpha,
                            sageo_beta=args.semantic_bayes_sageo_beta,
                            attack_scope=args.semantic_bayes_scope,
                            prior_mode=args.semantic_bayes_prior,
                            open_world_size=args.semantic_bayes_open_world_size,
                            open_world_seed=args.semantic_bayes_open_world_seed,
                            include_eval_pairs=args.semantic_bayes_include_eval_pairs,
                            distance_decay_tau_km=args.semantic_bayes_distance_decay_tau_km,
                        )
                        topk = resultAnalyser.analyse_semantic_bayes_hit_rate(
                            [str(file_path) for file_path in files],
                            str(pairs_csv_path),
                            str(poi_shp_path),
                            method=method,
                            topk=args.semantic_topk,
                            max_rows_per_file=None,
                            sageo_alpha=args.semantic_bayes_sageo_alpha,
                            sageo_beta=args.semantic_bayes_sageo_beta,
                            attack_scope=args.semantic_bayes_scope,
                            prior_mode=args.semantic_bayes_prior,
                            open_world_size=args.semantic_bayes_open_world_size,
                            open_world_seed=args.semantic_bayes_open_world_seed,
                            include_eval_pairs=args.semantic_bayes_include_eval_pairs,
                            distance_decay_tau_km=args.semantic_bayes_distance_decay_tau_km,
                        )
            srdr_series.append(srdr)
            if with_semantic_privacy:
                ssr_series.append(ssr)
                topk_series.append(topk)
            labels.append(_method_label(method))
            colors.append(_method_color(method))

            for idx, epsilon in enumerate(epsilons):
                row = {
                    "area": area,
                    "trans_mode": args.trans_mode,
                    "method": method,
                    "epsilon": epsilon,
                    "srdr": float(srdr[idx]),
                }
                if with_semantic_privacy:
                    row["semantic_top1"] = float(ssr[idx])
                    row[f"semantic_top{args.semantic_topk}"] = float(topk[idx])
                    row["semantic_attack"] = args.semantic_attack
                    if args.semantic_attack == "bayes":
                        row["bayes_scope"] = args.semantic_bayes_scope
                        row["bayes_prior"] = args.semantic_bayes_prior
                        row["open_world_size"] = int(args.semantic_bayes_open_world_size)
                        row["open_world_seed"] = int(args.semantic_bayes_open_world_seed)
                report_rows.append(row)

        if not srdr_series:
            print(f"[warn] area={area} has no plottable methods.")
            continue
        print(f"[info] area={area} epsilons={epsilons}")
        for label, series in zip(labels, srdr_series):
            print(f"[info] {label}: {series}")
        if with_semantic_privacy:
            for label, series in zip(labels, ssr_series):
                if args.semantic_attack == "nearest":
                    print(f"[info] {label} SSR(non-transport nearest): {series}")
                else:
                    print(f"[info] {label} Bayesian semantic Top-1 hit: {series}")
            for label, series in zip(labels, topk_series):
                if args.semantic_attack == "nearest":
                    print(f"[info] {label} Top-{args.semantic_topk} semantic hit: {series}")
                else:
                    print(
                        f"[info] {label} Bayesian semantic Top-{args.semantic_topk} hit: {series}"
                    )
        plot.draw_srdr_epsilon_comparison(
            srdr_series=srdr_series,
            epsilons=epsilons,
            labels=labels,
            colors=colors,
            area=area,
            transMode=args.trans_mode,
        )
        if with_semantic_privacy:
            if args.semantic_attack == "nearest":
                reid_ylabel = "Semantic Re-ID Rate (SSR, non-transport nearest)"
                reid_suffix = "semantic_reid_baselines"
                topk_ylabel = f"Semantic Top-{args.semantic_topk} Hit Rate"
                topk_suffix = f"semantic_top{args.semantic_topk}_hit_baselines"
            else:
                reid_ylabel = "Semantic Re-ID Rate (Bayesian Top-1 hit)"
                if args.semantic_bayes_scope == "open_world":
                    reid_suffix = "semantic_bayes_openworld_reid_baselines"
                    topk_suffix = (
                        f"semantic_bayes_openworld_top{args.semantic_topk}_hit_baselines"
                    )
                else:
                    reid_suffix = "semantic_bayes_closedworld_reid_baselines"
                    topk_suffix = (
                        f"semantic_bayes_closedworld_top{args.semantic_topk}_hit_baselines"
                    )
                topk_ylabel = f"Semantic Top-{args.semantic_topk} Hit Rate (Bayesian)"
            plot.draw_semantic_privacy_epsilon_comparison(
                ssr_series=ssr_series,
                epsilons=epsilons,
                labels=labels,
                colors=colors,
                area=area,
                transMode=args.trans_mode,
                ylabel=reid_ylabel,
                output_suffix=reid_suffix,
            )
            plot.draw_semantic_privacy_epsilon_comparison(
                ssr_series=topk_series,
                epsilons=epsilons,
                labels=labels,
                colors=colors,
                area=area,
                transMode=args.trans_mode,
                ylabel=topk_ylabel,
                output_suffix=topk_suffix,
            )

    if args.semantic_bayes_report_csv and report_rows:
        output_path = _resolve_output_path(args.semantic_bayes_report_csv)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(report_rows).to_csv(output_path, index=False)
        print(f"[info] semantic report csv saved: {output_path}")


if __name__ == "__main__":
    main()
