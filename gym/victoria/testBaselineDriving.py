import argparse
import json
import time
from pathlib import Path

import geopandas as gpd
import networkx as nx
import numpy as np
import pandas as pd
from geopy.distance import great_circle
from shapely import Point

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
    return pois_gdf, transit_grids, pois_grids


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


def _sample_standard_geoi(point, epsilon, k, transit_rows):
    candidates = _select_standard_candidates(transit_rows)
    if not candidates:
        return None
    return pem.choice(candidates, point, epsilon / k if k > 0 else epsilon, k)


def _sample_sageo(point, epsilon, k, transit_rows, pois_rows, alpha, beta):
    candidates = _select_standard_candidates(transit_rows)
    if not candidates:
        return None
    if epsilon <= 0:
        return np.random.choice(candidates, size=k)
    s_base = _semantic_sensitivity(pois_rows)
    weights = []
    for candidate in candidates:
        d = great_circle((candidate.y, candidate.x), (point[1], point[0])).kilometers
        # Eq.(7): s' = s^(beta*d+1), Eq.(5): l = alpha*s', Eq.(6): D = d+l.
        s_prime = s_base ** (beta * d + 1.0)
        l_curve = alpha * s_prime
        curved_distance = d + l_curve
        curved_distance = max(curved_distance, 1e-9)
        weight = (epsilon * epsilon / (2.0 * np.pi * curved_distance)) * np.exp(
            -epsilon * curved_distance
        )
        weights.append(weight)
    probs = np.array(weights, dtype=float)
    probs_sum = probs.sum()
    if probs_sum <= 0:
        probs = np.ones(len(candidates), dtype=float) / len(candidates)
    else:
        probs = probs / probs_sum
    return np.random.choice(candidates, size=k, p=probs)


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
    alpha,
    beta,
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
        return _sample_standard_geoi(point, epsilon, k, transit_rows)
    if method == "sageo":
        return _sample_sageo(point, epsilon, k, transit_rows, pois_rows, alpha, beta)
    raise ValueError(f"Unsupported method: {method}")


def _run_for_method_area_epsilon(
    method,
    area,
    epsilon,
    args,
    dt,
    transit_grids,
    pois_grids,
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
                args.alpha,
                args.beta,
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
                args.alpha,
                args.beta,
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
    parser_.add_argument("--overwrite", action="store_true")
    return parser_.parse_args()


def main():
    args = _parse_args()
    epsilons = list(range(args.eps_start, args.eps_end + 1, args.eps_step))
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    for area in args.areas:
        dt = _load_pairs(area)
        pois_gdf, transit_grids, pois_grids = _load_grids(area)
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
                    privacy_weight_dict,
                )


if __name__ == "__main__":
    main()
