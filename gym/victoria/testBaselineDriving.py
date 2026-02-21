import argparse
import json
import time
from pathlib import Path

import geopandas as gpd
import networkx as nx
import numpy as np
import pandas as pd
from shapely import Point
from shapely.strtree import STRtree

import dataset
import lbs
import parser as route_parser
import partition
import pem
import tsr


BASE_DIR = Path(__file__).resolve().parents[2]
RESULTS_DIR = BASE_DIR / "results"
DATASET_DIR = BASE_DIR / "dataset"

CENTRE_TOP_LEFT = (113.28000, 23.15630)
CENTRE_BOTTOM_RIGHT = (113.42000, 23.03300)
SUBURB_TOP_LEFT = (113.28750, 23.34322)
SUBURB_BOTTOM_RIGHT = (113.38750, 23.24322)

SENSITIVE_LEVEL_DICT = {
    "科教文化服务;学校;高等院校": 1,
    "医疗保健服务;综合医院;综合医院": 2,
    "生活服务;美容美发店;美容美发店": 3,
}
LEVEL_COEFFICIENTS_DICT = {
    1: 8,
    2: 4,
    3: 1,
}
# Paper-aligned sensitivity examples: low=0.15, mid=0.55, high=0.95.
LEVEL_TO_SENSITIVITY = {
    1: 0.95,
    2: 0.55,
    3: 0.15,
}


def _safe_list(value):
    return value if isinstance(value, list) else []


def _select_area_box(area):
    if area == "centre":
        return CENTRE_TOP_LEFT, CENTRE_BOTTOM_RIGHT
    if area == "suburb":
        return SUBURB_TOP_LEFT, SUBURB_BOTTOM_RIGHT
    raise ValueError(f"Unsupported area: {area}")


def _load_pairs(area):
    return pd.read_csv(DATASET_DIR / f"guangzhou_{area}_pois_pairs.csv")


def _load_grids(area, resolution=10):
    top_left, bottom_right = _select_area_box(area)
    pois_gdf = dataset.load_city_pois_gdf("guangzhou", area)
    transits_gdf = dataset.load_city_transits_gdf("guangzhou", area)
    transit_grids = partition.partition_pois_into_grids(
        resolution, top_left, bottom_right, transits_gdf
    )
    pois_grids = partition.partition_pois_into_grids(
        resolution, top_left, bottom_right, pois_gdf
    )
    transit_candidates = _extract_all_transit_candidates(transits_gdf)
    sensitive_semantic_index = _build_sensitive_semantic_index(pois_gdf)
    return (
        pois_gdf,
        transit_grids,
        pois_grids,
        transit_candidates,
        sensitive_semantic_index,
    )


def _extract_all_transit_candidates(transits_gdf):
    candidates = []
    seen = set()
    for geometry in transits_gdf.geometry:
        if geometry is None or geometry.is_empty:
            continue
        if geometry.geom_type == "Point":
            point_list = [geometry]
        elif geometry.geom_type == "MultiPoint":
            point_list = list(geometry.geoms)
        else:
            continue
        for point in point_list:
            key = (round(float(point.x), 7), round(float(point.y), 7))
            if key in seen:
                continue
            seen.add(key)
            candidates.append(point)
    return candidates


def _base_sensitivity_for_semtypes(sem_types):
    if sem_types is None:
        return None
    max_s = 0.0
    for sem_type in str(sem_types).split("|"):
        sem_type = sem_type.strip()
        for key, level in SENSITIVE_LEVEL_DICT.items():
            if sem_type.startswith(key):
                max_s = max(max_s, LEVEL_TO_SENSITIVITY[level])
    return max_s if max_s > 0 else None


def _build_sensitive_semantic_index(pois_gdf):
    geometries = []
    sensitivities = []
    for row in pois_gdf.itertuples():
        sensitivity = _base_sensitivity_for_semtypes(getattr(row, "semTypes", ""))
        if sensitivity is None:
            continue
        geometry = getattr(row, "geometry", None)
        if geometry is None or geometry.is_empty or geometry.geom_type != "Point":
            continue
        geometries.append(geometry)
        sensitivities.append(float(sensitivity))
    if not geometries:
        return None
    return {
        "tree": STRtree(geometries),
        "geometries": geometries,
        "sensitivities": sensitivities,
    }


def _nearest_sensitive_center(point, sensitive_semantic_index):
    if sensitive_semantic_index is None:
        return point, LEVEL_TO_SENSITIVITY[3]
    point_geom = Point(point)
    nearest_idx = sensitive_semantic_index["tree"].nearest(point_geom)
    if nearest_idx is None:
        return point, LEVEL_TO_SENSITIVITY[3]
    nearest_idx = int(nearest_idx)
    center = sensitive_semantic_index["geometries"][nearest_idx]
    sensitivity = sensitive_semantic_index["sensitivities"][nearest_idx]
    return (float(center.x), float(center.y)), float(sensitivity)


def _build_privacy_weight_dict(sensitive_level_dict, level_coefficients_dict, pois_gdf, epsilon):
    sensitive_counts = {key: 0 for key in sensitive_level_dict}
    for row in pois_gdf.itertuples():
        sem_types = str(getattr(row, "semTypes", ""))
        for key in sensitive_level_dict:
            if sem_types.startswith(key):
                sensitive_counts[key] += 1
    total_coefficient = 0.0
    for key, count in sensitive_counts.items():
        level = sensitive_level_dict[key]
        total_coefficient += count * level_coefficients_dict[level]
    if total_coefficient <= 0:
        return {key: 0.0 for key in sensitive_level_dict}
    unit_mass = epsilon / total_coefficient
    privacy_weight_dict = {}
    for key in sensitive_level_dict:
        level = sensitive_level_dict[key]
        privacy_weight_dict[key] = unit_mass * level_coefficients_dict[level]
    return privacy_weight_dict


def _joined_rows(transit_grids, pois_grids, point):
    point_gdf = gpd.GeoDataFrame(geometry=[Point(point)], crs="EPSG:4326")
    transit_rows = gpd.sjoin(transit_grids, point_gdf, predicate="contains")
    pois_rows = gpd.sjoin(pois_grids, point_gdf, predicate="contains")
    transit_rows = transit_rows.sort_values(by=["resolutions"], ascending=[False])
    pois_rows = pois_rows.sort_values(by=["resolutions"], ascending=[False])
    return transit_rows.reset_index(drop=True), pois_rows.reset_index(drop=True)


def _select_fmsr_candidates(transit_rows, pois_rows, l_diversity, pois_min):
    n = min(len(transit_rows), len(pois_rows))
    for i in range(n):
        transit_row = transit_rows.iloc[i]
        pois_row = pois_rows.iloc[i]
        if (
            int(transit_row.get("poisCount", 0)) >= pois_min
            and int(pois_row.get("semTypesCount", 0)) >= l_diversity
        ):
            candidates = _safe_list(transit_row.get("poisCollections"))
            if candidates:
                return candidates, _safe_list(pois_row.get("semTypesCollections"))
    for i in range(len(transit_rows)):
        candidates = _safe_list(transit_rows.iloc[i].get("poisCollections"))
        if candidates:
            sem_types = _safe_list(pois_rows.iloc[min(i, len(pois_rows) - 1)].get("semTypesCollections")) if len(pois_rows) > 0 else []
            return candidates, sem_types
    return [], []


def _select_standard_candidates(transit_rows):
    for i in range(len(transit_rows)):
        candidates = _safe_list(transit_rows.iloc[i].get("poisCollections"))
        if candidates:
            return candidates
    return []


def _semantic_sensitivity(pois_rows):
    if len(pois_rows) == 0:
        return LEVEL_TO_SENSITIVITY[3]
    sem_types_collection = _safe_list(pois_rows.iloc[0].get("semTypesCollections"))
    max_s = 0.0
    for sem_types in sem_types_collection:
        for key, level in SENSITIVE_LEVEL_DICT.items():
            if str(sem_types).startswith(key):
                max_s = max(max_s, LEVEL_TO_SENSITIVITY[level])
    return max_s if max_s > 0 else LEVEL_TO_SENSITIVITY[3]


def _sample_fmsr(point, epsilon, k, transit_rows, pois_rows, l_diversity, pois_min, privacy_weight_dict):
    candidates, sem_types_collection = _select_fmsr_candidates(
        transit_rows, pois_rows, l_diversity, pois_min
    )
    if not candidates:
        return None
    effective_epsilon = float(epsilon)
    for sem_types in sem_types_collection:
        sem_types = str(sem_types)
        for sensitive_type, weight in privacy_weight_dict.items():
            if sem_types.startswith(sensitive_type):
                effective_epsilon -= weight
    effective_epsilon = max(effective_epsilon, 0.01)
    return pem.choice(candidates, point, effective_epsilon / k, k)


def _sample_standard_geoi(point, epsilon, k, transit_rows, all_transit_candidates, mode):
    candidates = all_transit_candidates if all_transit_candidates else _select_standard_candidates(transit_rows)
    if not candidates:
        return None
    effective_epsilon = epsilon / k if k > 0 else epsilon
    if mode == "discrete":
        return pem.choice_geo_i(candidates, point, effective_epsilon, k)
    if mode == "continuous":
        if effective_epsilon <= 0:
            return np.random.choice(candidates, size=k)
        sampled = []
        for _ in range(k):
            noisy_point = pem.sample_planar_laplace_point(point, effective_epsilon)
            nearest = pem.nearest_candidate(candidates, noisy_point)
            sampled.append(nearest)
        return np.array(sampled, dtype=object)
    raise ValueError(f"Unsupported standard Geo-I mode: {mode}")


def _sample_sageo(
    point,
    epsilon,
    k,
    transit_rows,
    pois_rows,
    all_transit_candidates,
    mode,
    alpha,
    beta,
    sensitive_semantic_index,
):
    candidates = (
        all_transit_candidates
        if all_transit_candidates
        else _select_standard_candidates(transit_rows)
    )
    if not candidates:
        return None
    if epsilon <= 0:
        return np.random.choice(candidates, size=k)

    weights = []
    if mode == "adapted":
        s_base = _semantic_sensitivity(pois_rows)
        for candidate in candidates:
            d = pem.projected_distance_km_points(point, (candidate.x, candidate.y))
            s_prime = s_base ** (beta * d + 1.0)
            l_curve = alpha * s_prime
            curved_distance = max(d + l_curve, 1e-9)
            weight = (epsilon * epsilon / (2.0 * np.pi * curved_distance)) * np.exp(
                -epsilon * curved_distance
            )
            weights.append(weight)
    elif mode == "paper_aligned":
        center, s0 = _nearest_sensitive_center(point, sensitive_semantic_index)
        d_center = pem.projected_distance_km_points(point, center)
        s_prime = s0 ** (beta * d_center + 1.0)
        for candidate in candidates:
            d = pem.projected_distance_km_points(point, (candidate.x, candidate.y))
            l_curve = alpha * (s_prime ** (beta * d + 1.0))
            # Use curved distance D=d+l as the radial variable in the Laplace-like kernel.
            curved_distance = max(d + l_curve, 1e-12)
            # Eq.(10)-style radial form: Fε ∝ D * exp(-εD), constants omitted in normalization.
            weight = curved_distance * np.exp(-epsilon * curved_distance)
            weights.append(weight)
    else:
        raise ValueError(f"Unsupported SAGEO mode: {mode}")

    probs = np.array(weights, dtype=float)
    probs_sum = probs.sum()
    if probs_sum <= 0:
        probs = np.ones(len(candidates), dtype=float) / len(candidates)
    else:
        probs = probs / probs_sum
    return np.random.choice(candidates, size=k, p=probs)


def _build_baseline_metadata(method, args, epsilon):
    if method == "standard_geoi":
        if args.standard_geoi_mode == "continuous":
            baseline_impl = "andres2013-near-strict-continuous"
        else:
            baseline_impl = "andres2013-adapted-discrete"
        baseline_meta = {
            "mode": args.standard_geoi_mode,
            "epsilon": float(epsilon),
            "domain": "global_transit_candidates",
            "distance": "projected_euclidean_km",
        }
        return baseline_impl, baseline_meta

    if method == "sageo":
        if args.sageo_mode == "paper_aligned":
            baseline_impl = "min2024-paper-aligned-same-task"
            sensitivity_center = "nearest_sensitive_poi"
            kernel = "D_exp_neg_epsilon_D_with_D_eq_d_plus_l"
        else:
            baseline_impl = "min2024-adapted-same-task"
            sensitivity_center = "current_grid_semantics"
            kernel = "epsilon2_over_2piD_exp_neg_epsilon_D"
        baseline_meta = {
            "mode": args.sageo_mode,
            "epsilon": float(epsilon),
            "alpha": float(args.sageo_alpha),
            "beta": float(args.sageo_beta),
            "domain": "global_transit_candidates",
            "distance": "projected_euclidean_km",
            "sensitivityCenter": sensitivity_center,
            "kernel": kernel,
        }
        return baseline_impl, baseline_meta

    return None, None


def _parse_route_graph(route, trans_mode):
    if trans_mode == lbs.bicycling:
        parsed = route_parser.parse_bicycling_route_to_digraph(route)
    else:
        parsed = route_parser.parse_free_route_to_digraph(route)
    if not parsed:
        return None
    return parsed[0]


def _route_merge_and_quality(origin, destination, shift_origin, shift_destination, strategy, trans_mode):
    origin_str = tsr.locationToLocationStr(origin)
    destination_str = tsr.locationToLocationStr(destination)
    shift_origin_str = tsr.locationToLocationStr(shift_origin)
    shift_destination_str = tsr.locationToLocationStr(shift_destination)
    r1 = lbs.get_route_plan(
        origin=shift_origin_str,
        destination=shift_destination_str,
        transMode=trans_mode,
        strategy=strategy,
        city="guangzhou",
    )
    r2 = lbs.get_route_plan(
        origin=origin_str,
        destination=shift_origin_str,
        transMode=trans_mode,
        strategy=strategy,
        city="guangzhou",
    )
    r3 = lbs.get_route_plan(
        origin=shift_destination_str,
        destination=destination_str,
        transMode=trans_mode,
        strategy=strategy,
        city="guangzhou",
    )
    if r1 is None or r2 is None or r3 is None:
        return None, None
    g1 = _parse_route_graph(r1, trans_mode)
    g2 = _parse_route_graph(r2, trans_mode)
    g3 = _parse_route_graph(r3, trans_mode)
    if g1 is None or g2 is None or g3 is None:
        return None, None
    merged_graph = nx.compose_all([g1, g2, g3])
    try:
        route = nx.shortest_path(merged_graph, origin_str, destination_str)
    except Exception:
        return None, None
    quality = route_parser.calculate_route_service_quality_in_diGraph(
        route, merged_graph, trans_mode
    )
    return route, quality


def _sample_method(
    method,
    point,
    epsilon,
    k,
    transit_rows,
    pois_rows,
    l_diversity,
    pois_min,
    privacy_weight_dict,
    sageo_mode,
    sageo_alpha,
    sageo_beta,
    standard_geoi_mode,
    all_transit_candidates,
    sensitive_semantic_index,
):
    if method == "fmsr":
        return _sample_fmsr(
            point,
            epsilon,
            k,
            transit_rows,
            pois_rows,
            l_diversity,
            pois_min,
            privacy_weight_dict,
        )
    if method == "standard_geoi":
        return _sample_standard_geoi(
            point,
            epsilon,
            k,
            transit_rows,
            all_transit_candidates,
            standard_geoi_mode,
        )
    if method == "sageo":
        return _sample_sageo(
            point,
            epsilon,
            k,
            transit_rows,
            pois_rows,
            all_transit_candidates,
            sageo_mode,
            sageo_alpha,
            sageo_beta,
            sensitive_semantic_index,
        )
    raise ValueError(f"Unsupported method: {method}")


def _run_for_method_area_epsilon(
    method,
    area,
    epsilon,
    args,
    dt,
    transit_grids,
    pois_grids,
    transit_candidates,
    sensitive_semantic_index,
    privacy_weight_dict,
):
    output_path = RESULTS_DIR / (
        f"{args.trans_mode}_baseline_{method}_guangzhou_{area}_k={args.k}_epsilon={epsilon}"
        f"_poisMin={args.pois_min}_l={args.l_diversity}_results.txt"
    )
    if output_path.exists() and not args.overwrite:
        print(f"[skip] {output_path} exists")
        return

    seed_value = args.seed + epsilon * 11 + hash((area, method)) % 10007
    np.random.seed(seed_value)

    saved = 0
    with open(output_path, "w") as f:
        for row in dt.itertuples():
            if saved >= args.max_rows:
                break
            origin_pair = row.origin.split(",")
            destination_pair = row.destination.split(",")
            origin = (float(origin_pair[0]), float(origin_pair[1]))
            destination = (float(destination_pair[0]), float(destination_pair[1]))

            transit_rows_origin, pois_rows_origin = _joined_rows(
                transit_grids, pois_grids, origin
            )
            transit_rows_destination, pois_rows_destination = _joined_rows(
                transit_grids, pois_grids, destination
            )
            if len(transit_rows_origin) == 0 or len(transit_rows_destination) == 0:
                continue

            process_start = time.process_time()
            perf_start = time.perf_counter()
            origin_k = _sample_method(
                method,
                origin,
                epsilon,
                args.k,
                transit_rows_origin,
                pois_rows_origin,
                args.l_diversity,
                args.pois_min,
                privacy_weight_dict,
                args.sageo_mode,
                args.sageo_alpha,
                args.sageo_beta,
                args.standard_geoi_mode,
                transit_candidates,
                sensitive_semantic_index,
            )
            destination_k = _sample_method(
                method,
                destination,
                epsilon,
                args.k,
                transit_rows_destination,
                pois_rows_destination,
                args.l_diversity,
                args.pois_min,
                privacy_weight_dict,
                args.sageo_mode,
                args.sageo_alpha,
                args.sageo_beta,
                args.standard_geoi_mode,
                transit_candidates,
                sensitive_semantic_index,
            )
            if origin_k is None or destination_k is None:
                continue

            routes = []
            qualities = []
            shift_pairs = []
            for i, shift_origin in enumerate(origin_k):
                shift_destination = destination_k[i]
                route, quality = _route_merge_and_quality(
                    origin,
                    destination,
                    (shift_origin.x, shift_origin.y),
                    (shift_destination.x, shift_destination.y),
                    args.strategy,
                    args.trans_mode,
                )
                if route is None or quality is None:
                    continue
                routes.append(route)
                qualities.append(quality)
                shift_pairs.append(
                    f"{shift_origin.x},{shift_origin.y};{shift_destination.x},{shift_destination.y}"
                )
            if not qualities:
                continue
            true_route = lbs.get_route_plan(
                origin=tsr.locationToLocationStr(origin),
                destination=tsr.locationToLocationStr(destination),
                transMode=args.trans_mode,
                strategy=args.strategy,
                city="guangzhou",
            )
            if true_route is None:
                continue
            true_quality = route_parser.calculate_json_route_service_quality(
                true_route, args.trans_mode
            )
            return_quality = min(qualities, key=lambda x: x.get("duration", float("inf")))
            perf_end = time.perf_counter()
            process_end = time.process_time()
            save_dict = {
                "index": saved,
                "origin": origin,
                "destination": destination,
                "trueQuality": true_quality,
                "returnQuality": return_quality,
                "routes": routes,
                "qualities": qualities,
                "shiftPairs": shift_pairs,
                "perTimes": perf_end - perf_start,
                "processTimes": process_end - process_start,
            }
            if method in {"standard_geoi", "sageo"}:
                baseline_impl, baseline_meta = _build_baseline_metadata(
                    method, args, epsilon
                )
                save_dict["baselineImpl"] = baseline_impl
                save_dict["baselineMeta"] = baseline_meta
            f.write(json.dumps(save_dict) + "\n")
            saved += 1
            if saved % 20 == 0:
                print(
                    f"[{method}] area={area} epsilon={epsilon} saved={saved}/{args.max_rows}"
                )
    print(f"[done] {method} area={area} epsilon={epsilon} saved={saved}")


def _parse_args():
    parser_ = argparse.ArgumentParser(description="Run free-mode baselines for SRDR-epsilon.")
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
    parser_.add_argument("--l-diversity", type=int, default=10)
    parser_.add_argument("--pois-min", type=int, default=10)
    parser_.add_argument("--strategy", type=int, default=lbs.commonFasterDrivingStrategy)
    parser_.add_argument("--max-rows", type=int, default=200)
    parser_.add_argument("--seed", type=int, default=2026)
    parser_.add_argument("--alpha", type=float, default=20.0)
    parser_.add_argument("--beta", type=float, default=0.5)
    parser_.add_argument(
        "--sageo-mode",
        choices=["paper_aligned", "adapted"],
        default="paper_aligned",
    )
    parser_.add_argument("--sageo-alpha", type=float, default=None)
    parser_.add_argument("--sageo-beta", type=float, default=None)
    parser_.add_argument(
        "--standard-geoi-mode",
        choices=["discrete", "continuous"],
        default="discrete",
    )
    parser_.add_argument("--overwrite", action="store_true")
    return parser_.parse_args()


def main():
    args = _parse_args()
    if args.sageo_alpha is None:
        args.sageo_alpha = args.alpha
    if args.sageo_beta is None:
        args.sageo_beta = args.beta
    epsilons = list(range(args.eps_start, args.eps_end + 1, args.eps_step))
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    for area in args.areas:
        dt = _load_pairs(area)
        (
            pois_gdf,
            transit_grids,
            pois_grids,
            transit_candidates,
            sensitive_semantic_index,
        ) = _load_grids(area)
        for epsilon in epsilons:
            privacy_weight_dict = _build_privacy_weight_dict(
                SENSITIVE_LEVEL_DICT, LEVEL_COEFFICIENTS_DICT, pois_gdf, epsilon
            )
            for method in args.methods:
                _run_for_method_area_epsilon(
                    method,
                    area,
                    epsilon,
                    args,
                    dt,
                    transit_grids,
                    pois_grids,
                    transit_candidates,
                    sensitive_semantic_index,
                    privacy_weight_dict,
                )


if __name__ == "__main__":
    main()
