import json
import re
from geopy.distance import great_circle
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from pyproj import Transformer
from shapely import Point
from shapely.strtree import STRtree


def analyseTransitData(filePaths):
    RDRs = []
    RTRs = []
    RCRs = []
    RTFRs = []
    Distances = []
    for filePath in filePaths:
        totalRDR = 0.0
        totalRTR = 0.0
        totalRCR = 0.0
        totalRTFR = 0.0
        totalDistances = 0.0
        n = 0
        with open(filePath,'r') as file:
            for line in file:
                n += 1
                line = line.strip()
                result = json.loads(line)
                qualities = result['qualities']
                trueQuality = result['trueQuality']
                for quality in qualities:
                    if quality.get('duration',0) < trueQuality.get('duration',0):
                        trueQuality = quality
                returnQuality  = result['returnQuality']
                shiftPairs = result['shiftPairs']
                rdr = returnQuality['distance']/trueQuality['distance'] if trueQuality['distance'] != 0 else 1
                rcr = returnQuality['cost']/trueQuality['cost'] if trueQuality['cost'] != 0 else 1
                rtr = returnQuality.get('duration',0)/trueQuality.get('duration',0) if trueQuality.get('duration',0) != 0 else 1
                # print(rtr)
                rtfr = returnQuality['transferCount']/trueQuality['transferCount'] if trueQuality['transferCount'] != 0 else 1
                totalRCR += rcr
                totalRDR += rdr
                totalRTFR += rtfr
                totalRTR += rtr
                distance = 0.0
                origin = result['origin']
                destination = result['destination']
                for shiftPair in shiftPairs:
                    dopairs = shiftPair.split(';')
                    originPair = dopairs[0].split(',')
                    destPair = dopairs[1].split(',')
                    distance += great_circle((float(originPair[1]),float(originPair[0])),(origin[1],origin[0])).meters
                    distance += great_circle((float(destPair[1]),float(destPair[0])),(destination[1],destination[0])).meters
                totalDistances += distance/(len(shiftPairs)*2)
        RCRs.append(totalRCR/n)
        RDRs.append(totalRDR/n)
        RTFRs.append(totalRTFR/n)
        RTRs.append(totalRTR/n)
        Distances.append(totalDistances/n/1000)            
    return [RDRs,RTRs,RCRs,RTFRs,Distances]

def analyseTransitData1(filePaths):
    processTimes = []
    totalTimes = []
    for filePath in filePaths:
        totalTime = 0.0
        totalProcessTime = 0.0
        n = 0
        with open(filePath,'r') as file:
            for line in file:
                n += 1
                line = line.strip()
                result = json.loads(line)
                processTime = abs(float(result['processTime']))
                time = abs(float(result['time']))     
                totalProcessTime += processTime
                totalTime += time
        processTimes.append(totalProcessTime/n)
        totalTimes.append(totalTime/n)    
    return [processTimes,totalTimes]
            
                
def analyseFreeData(filePaths):
    RDRs = []
    RTRs = []
    Distances = []
    for filePath in filePaths:
        totalRDR = 0.0
        totalRTR = 0.0
        totalDistances = 0.0
        n = 0
        with open(filePath,'r') as file:
            for line in file:
                n += 1
                line = line.strip()
                result = json.loads(line)
                trueQuality  = result['trueQuality']
                returnQuality  = result['returnQuality']
                qualities = result['qualities']
                for quality in qualities:
                    if quality.get('duration',0) < trueQuality.get('duration',0):
                        trueQuality = quality
                shiftPairs = result['shiftPairs']
                rdr = int(returnQuality['distance'])/int(trueQuality['distance']) if trueQuality['distance'] != 0 else 1
                rtr = int(returnQuality.get('duration',0))/int(trueQuality.get('duartion',0)) if trueQuality.get('duartion',0) != 0 else 1
                totalRDR += rdr
                totalRTR += rtr
                distance = 0.0
                origin = result['origin']
                destination = result['destination']
                for shiftPair in shiftPairs:
                    dopairs = shiftPair.split(';')
                    originPair = dopairs[0].split(',')
                    destPair = dopairs[1].split(',')
                    distance += great_circle((float(originPair[1]),float(originPair[0])),(origin[1],origin[0])).meters
                    distance += great_circle((float(destPair[1]),float(destPair[0])),(destination[1],destination[0])).meters
                totalDistances += distance/(len(shiftPairs)*2)
        RDRs.append(totalRDR/n)
        RTRs.append(totalRTR/n)
        Distances.append(totalDistances/n/1000)            
    return [RDRs,RTRs,Distances]
                
def analyseFreeData1(filePaths):
    processTimes = []
    totalTimes = []
    for filePath in filePaths:
        totalTime = 0.0
        totalProcessTime = 0.0
        n = 0
        with open(filePath,'r') as file:
            for line in file:
                n += 1
                line = line.strip()
                result = json.loads(line)
                processTime = abs(float(result['processTimes']))
                time = abs(float(result['perTimes']))     
                totalProcessTime += processTime
                totalTime += time
        processTimes.append(totalProcessTime/n)
        totalTimes.append(totalTime/n)    
    return [processTimes,totalTimes]


def analyse_srdr_only(file_paths, max_rows_per_file=None):
    srdrs = []
    for file_path in file_paths:
        total_srdr = 0.0
        n = 0
        with open(file_path, 'r') as file:
            for line in file:
                if max_rows_per_file is not None and n >= max_rows_per_file:
                    break
                line = line.strip()
                if not line:
                    continue
                result = json.loads(line)
                true_quality = result.get('trueQuality', {})
                return_quality = result.get('returnQuality', {})
                true_distance = float(true_quality.get('distance', 0))
                return_distance = float(return_quality.get('distance', 0))
                srdr = return_distance / true_distance if true_distance != 0 else 1.0
                total_srdr += srdr
                n += 1
        if n == 0:
            raise ValueError(f"No valid records found in {file_path}")
        srdrs.append(total_srdr / n)
    return srdrs


_SENSITIVE_LEVEL_DICT = {
    "科教文化服务;学校;高等院校": 1,
    "医疗保健服务;综合医院;综合医院": 2,
    "生活服务;美容美发店;美容美发店": 3,
}
_LEVEL_TO_SENSITIVITY = {
    1: 0.95,
    2: 0.55,
    3: 0.15,
}

_TO_METER = Transformer.from_crs("EPSG:4326", "EPSG:3857", always_xy=True)
_POI_INDEX_CACHE = {}
_PAIR_GT_CACHE = {}
_BAYES_CONTEXT_CACHE = {}


def _coord_key(point):
    lon = float(point[0])
    lat = float(point[1])
    return int(round(lon * 10_000_000)), int(round(lat * 10_000_000))


def _point_to_meter_xy(point):
    x, y = _TO_METER.transform(float(point[0]), float(point[1]))
    return float(x), float(y)


def _logsumexp(values, axis=None):
    values = np.asarray(values, dtype=float)
    if values.size == 0:
        return -np.inf
    vmax = np.max(values, axis=axis, keepdims=True)
    stable = np.exp(values - vmax)
    summed = np.sum(stable, axis=axis, keepdims=True)
    out = np.log(summed) + vmax
    if axis is None:
        return float(out.reshape(-1)[0])
    return np.squeeze(out, axis=axis)


def _extract_epsilon_from_path(file_path):
    match = re.search(r"epsilon=([0-9]+(?:\.[0-9]+)?)", str(file_path))
    if match is None:
        raise ValueError(f"Cannot parse epsilon from file path: {file_path}")
    return float(match.group(1))


def _split_semantic_tags(sem_types):
    if sem_types is None:
        return []
    return [tag.strip() for tag in str(sem_types).split("|") if str(tag).strip()]


def _semantic_sensitivity_score(tag):
    for key, level in _SENSITIVE_LEVEL_DICT.items():
        if str(tag).startswith(key):
            return _LEVEL_TO_SENSITIVITY[level]
    return 0.0


def _base_sensitivity_for_semtypes(sem_types):
    tags = _split_semantic_tags(sem_types)
    if not tags:
        return None
    max_s = 0.0
    for tag in tags:
        score = _semantic_sensitivity_score(tag)
        if score > max_s:
            max_s = score
    return max_s if max_s > 0 else None


def _pick_highest_sensitive_tag(sem_types):
    tags = _split_semantic_tags(sem_types)
    if not tags:
        return ""
    best_tag = tags[0]
    best_score = _semantic_sensitivity_score(best_tag)
    for tag in tags[1:]:
        score = _semantic_sensitivity_score(tag)
        if score > best_score:
            best_tag = tag
            best_score = score
    return best_tag


def _semantic_level1_from_semtypes(sem_types):
    best_tag = _pick_highest_sensitive_tag(sem_types)
    if not best_tag:
        return ""
    return best_tag.split(";")[0].strip()


def _load_ground_truth_pairs(pairs_csv_path):
    path = str(Path(pairs_csv_path).resolve())
    if path in _PAIR_GT_CACHE:
        return _PAIR_GT_CACHE[path]

    dt = pd.read_csv(path)
    mapping = {}
    for row in dt.itertuples():
        origin_str = getattr(row, "origin", "")
        destination_str = getattr(row, "destination", "")
        if not origin_str or not destination_str:
            continue
        origin_pair = tuple(float(v) for v in str(origin_str).split(","))
        destination_pair = tuple(float(v) for v in str(destination_str).split(","))
        origin_sem = _semantic_level1_from_semtypes(getattr(row, "originType", ""))
        destination_sem = _semantic_level1_from_semtypes(
            getattr(row, "destinationType", "")
        )
        key = (_coord_key(origin_pair), _coord_key(destination_pair))
        mapping[key] = (origin_sem, destination_sem)
    _PAIR_GT_CACHE[path] = mapping
    return mapping


def _build_poi_index(poi_shp_path):
    path = str(Path(poi_shp_path).resolve())
    if path in _POI_INDEX_CACHE:
        return _POI_INDEX_CACHE[path]

    gdf = gpd.read_file(path)
    geometries = []
    sem_types = []
    sensitive_geometries = []
    sensitive_values = []
    for row in gdf.itertuples():
        geom = getattr(row, "geometry", None)
        if geom is None or geom.is_empty or geom.geom_type != "Point":
            continue
        x, y = _TO_METER.transform(float(geom.x), float(geom.y))
        point_m = Point(float(x), float(y))
        sem_value = getattr(row, "semTypes", "")
        geometries.append(point_m)
        sem_types.append(sem_value)
        sensitivity = _base_sensitivity_for_semtypes(sem_value)
        if sensitivity is not None:
            sensitive_geometries.append(point_m)
            sensitive_values.append(float(sensitivity))
    if not geometries:
        raise ValueError(f"No valid point geometry found in {poi_shp_path}")

    sem_level1 = [_semantic_level1_from_semtypes(item) for item in sem_types]
    xy = np.array([(geom.x, geom.y) for geom in geometries], dtype=float)

    non_transport_indices = [
        i for i, sem1 in enumerate(sem_level1) if sem1 and sem1 != "交通设施服务"
    ]
    if non_transport_indices:
        non_transport_geometries = [geometries[i] for i in non_transport_indices]
        non_transport_sem = [sem_level1[i] for i in non_transport_indices]
        non_transport_xy = xy[non_transport_indices]
        non_transport_tree = STRtree(non_transport_geometries)
    else:
        non_transport_geometries = geometries
        non_transport_sem = sem_level1
        non_transport_xy = xy
        non_transport_tree = STRtree(non_transport_geometries)

    tree = STRtree(geometries)
    if sensitive_geometries:
        sensitive_tree = STRtree(sensitive_geometries)
        sensitive_xy = np.array(
            [(geom.x, geom.y) for geom in sensitive_geometries], dtype=float
        )
        sensitive_s = np.array(sensitive_values, dtype=float)
    else:
        sensitive_tree = None
        sensitive_xy = np.zeros((0, 2), dtype=float)
        sensitive_s = np.zeros((0,), dtype=float)

    cache_item = {
        "tree": tree,
        "semTypes": sem_types,
        "semLevel1": sem_level1,
        "xy": xy,
        "nonTransportTree": non_transport_tree,
        "nonTransportSemLevel1": non_transport_sem,
        "nonTransportXY": non_transport_xy,
        "sensitiveTree": sensitive_tree,
        "sensitiveXY": sensitive_xy,
        "sensitiveSensitivity": sensitive_s,
    }
    _POI_INDEX_CACHE[path] = cache_item
    return cache_item


def _nearest_semantic_level1(point, poi_index):
    x, y = _TO_METER.transform(float(point[0]), float(point[1]))
    query = Point(float(x), float(y))
    nearest_idx = poi_index["tree"].nearest(query)
    if not isinstance(nearest_idx, (int, np.integer)):
        raise ValueError("Unsupported STRtree nearest return type")
    nearest_idx = int(nearest_idx)
    sem_types = poi_index["semTypes"][nearest_idx]
    return _semantic_level1_from_semtypes(sem_types)


def _nearest_non_transport_semantic_level1(point, poi_index):
    x, y = _TO_METER.transform(float(point[0]), float(point[1]))
    query = Point(float(x), float(y))
    nearest_idx = poi_index["nonTransportTree"].nearest(query)
    if not isinstance(nearest_idx, (int, np.integer)):
        raise ValueError("Unsupported STRtree nearest return type")
    nearest_idx = int(nearest_idx)
    return poi_index["nonTransportSemLevel1"][nearest_idx]


def _topk_non_transport_semantic_level1(point, poi_index, topk):
    x, y = _TO_METER.transform(float(point[0]), float(point[1]))
    query = Point(float(x), float(y))
    tree = poi_index["nonTransportTree"]
    sem_level1 = poi_index["nonTransportSemLevel1"]
    xy = poi_index["nonTransportXY"]
    n_points = len(sem_level1)
    if n_points == 0:
        return []
    k = min(int(topk), n_points)
    radius_m = 100.0
    max_radius_m = 50_000.0
    candidate_idx = np.array([], dtype=int)

    while True:
        candidate_idx = tree.query(query.buffer(radius_m))
        if len(candidate_idx) >= k or radius_m >= max_radius_m:
            break
        radius_m *= 2.0

    if len(candidate_idx) == 0:
        nearest_idx = tree.nearest(query)
        if not isinstance(nearest_idx, (int, np.integer)):
            return []
        candidate_idx = np.array([int(nearest_idx)], dtype=int)

    candidate_idx = np.unique(candidate_idx.astype(int))
    candidate_xy = xy[candidate_idx]
    distances = np.hypot(candidate_xy[:, 0] - x, candidate_xy[:, 1] - y)
    order = np.argsort(distances)[:k]
    nearest_indices = candidate_idx[order]
    return [sem_level1[i] for i in nearest_indices if sem_level1[i]]


def _parse_shift_pair(shift_pair):
    pairs = str(shift_pair).split(";")
    if len(pairs) != 2:
        return None
    try:
        origin_pair = tuple(float(v) for v in pairs[0].split(","))
        destination_pair = tuple(float(v) for v in pairs[1].split(","))
    except Exception:
        return None
    if len(origin_pair) != 2 or len(destination_pair) != 2:
        return None
    return origin_pair, destination_pair


def analyse_semantic_reid_rate(
    file_paths, pairs_csv_path, poi_shp_path, max_rows_per_file=None
):
    gt_map = _load_ground_truth_pairs(pairs_csv_path)
    poi_index = _build_poi_index(poi_shp_path)
    rates = []

    for file_path in file_paths:
        total_rate = 0.0
        n = 0
        with open(file_path, "r") as file:
            for line in file:
                if max_rows_per_file is not None and n >= max_rows_per_file:
                    break
                line = line.strip()
                if not line:
                    continue
                result = json.loads(line)
                origin = result.get("origin", [])
                destination = result.get("destination", [])
                if len(origin) < 2 or len(destination) < 2:
                    continue

                key = (_coord_key(origin), _coord_key(destination))
                true_sem = gt_map.get(key)
                if true_sem is None:
                    reverse = gt_map.get((key[1], key[0]))
                    if reverse is None:
                        continue
                    true_origin_sem, true_destination_sem = reverse[1], reverse[0]
                else:
                    true_origin_sem, true_destination_sem = true_sem

                shift_pairs = result.get("shiftPairs", [])
                if not shift_pairs:
                    continue

                origin_hits = []
                destination_hits = []
                for shift_pair in shift_pairs:
                    parsed = _parse_shift_pair(shift_pair)
                    if parsed is None:
                        continue
                    shift_origin, shift_destination = parsed
                    pred_origin_sem = _nearest_non_transport_semantic_level1(
                        shift_origin, poi_index
                    )
                    pred_destination_sem = _nearest_non_transport_semantic_level1(
                        shift_destination, poi_index
                    )
                    origin_hits.append(
                        1.0 if pred_origin_sem == str(true_origin_sem) else 0.0
                    )
                    destination_hits.append(
                        1.0 if pred_destination_sem == str(true_destination_sem) else 0.0
                    )
                if not origin_hits or not destination_hits:
                    continue
                record_rate = (float(np.mean(origin_hits)) + float(np.mean(destination_hits))) / 2.0
                total_rate += record_rate
                n += 1

        if n == 0:
            raise ValueError(f"No valid records found in {file_path}")
        rates.append(total_rate / n)

    return rates


def analyse_semantic_topk_hit_rate(
    file_paths, pairs_csv_path, poi_shp_path, topk=3, max_rows_per_file=None
):
    gt_map = _load_ground_truth_pairs(pairs_csv_path)
    poi_index = _build_poi_index(poi_shp_path)
    rates = []
    k = max(1, int(topk))

    for file_path in file_paths:
        total_rate = 0.0
        n = 0
        with open(file_path, "r") as file:
            for line in file:
                if max_rows_per_file is not None and n >= max_rows_per_file:
                    break
                line = line.strip()
                if not line:
                    continue
                result = json.loads(line)
                origin = result.get("origin", [])
                destination = result.get("destination", [])
                if len(origin) < 2 or len(destination) < 2:
                    continue

                key = (_coord_key(origin), _coord_key(destination))
                true_sem = gt_map.get(key)
                if true_sem is None:
                    reverse = gt_map.get((key[1], key[0]))
                    if reverse is None:
                        continue
                    true_origin_sem, true_destination_sem = reverse[1], reverse[0]
                else:
                    true_origin_sem, true_destination_sem = true_sem

                shift_pairs = result.get("shiftPairs", [])
                if not shift_pairs:
                    continue

                origin_hits = []
                destination_hits = []
                for shift_pair in shift_pairs:
                    parsed = _parse_shift_pair(shift_pair)
                    if parsed is None:
                        continue
                    shift_origin, shift_destination = parsed
                    pred_origin_list = _topk_non_transport_semantic_level1(
                        shift_origin, poi_index, k
                    )
                    pred_destination_list = _topk_non_transport_semantic_level1(
                        shift_destination, poi_index, k
                    )
                    origin_hits.append(
                        1.0 if str(true_origin_sem) in set(pred_origin_list) else 0.0
                    )
                    destination_hits.append(
                        1.0
                        if str(true_destination_sem) in set(pred_destination_list)
                        else 0.0
                    )
                if not origin_hits or not destination_hits:
                    continue
                record_rate = (
                    float(np.mean(origin_hits)) + float(np.mean(destination_hits))
                ) / 2.0
                total_rate += record_rate
                n += 1

        if n == 0:
            raise ValueError(f"No valid records found in {file_path}")
        rates.append(total_rate / n)

    return rates


def _prepare_sageo_sensitive_local(points_xy, poi_index):
    n = int(points_xy.shape[0])
    centers = np.array(points_xy, dtype=float, copy=True)
    sensitivities = np.full((n,), _LEVEL_TO_SENSITIVITY[3], dtype=float)
    tree = poi_index.get("sensitiveTree")
    sensitive_xy = poi_index.get("sensitiveXY")
    sensitive_s = poi_index.get("sensitiveSensitivity")
    if tree is not None and sensitive_xy is not None and len(sensitive_xy) > 0:
        for i in range(n):
            query = Point(float(points_xy[i, 0]), float(points_xy[i, 1]))
            idx = tree.nearest(query)
            if isinstance(idx, (int, np.integer)):
                j = int(idx)
                centers[i, 0] = float(sensitive_xy[j, 0])
                centers[i, 1] = float(sensitive_xy[j, 1])
                sensitivities[i] = float(sensitive_s[j])
    d_center = np.hypot(
        points_xy[:, 0] - centers[:, 0], points_xy[:, 1] - centers[:, 1]
    ) / 1000.0
    return centers, sensitivities, d_center


def _distance_bin_index(distance_km):
    if distance_km < 1.0:
        return 0
    if distance_km < 3.0:
        return 1
    if distance_km < 8.0:
        return 2
    return 3


def _round_meter_key(x, y):
    return int(round(float(x) * 10.0)), int(round(float(y) * 10.0))


def _build_open_world_candidate_pairs(
    pairs_csv_path,
    poi_index,
    open_world_size,
    open_world_seed,
    include_eval_pairs,
):
    dt = pd.read_csv(str(Path(pairs_csv_path).resolve()))
    if len(dt) == 0:
        raise ValueError(f"No rows found in {pairs_csv_path}")

    target_size = int(open_world_size)
    if target_size <= 0:
        raise ValueError("open_world_size must be > 0")

    non_transport_xy = np.asarray(poi_index["nonTransportXY"], dtype=float)
    non_transport_sem = list(poi_index["nonTransportSemLevel1"])
    valid_endpoint_idx = [i for i, sem in enumerate(non_transport_sem) if str(sem)]
    if len(valid_endpoint_idx) < 2:
        raise ValueError(
            "Not enough non-transport POI endpoints for open-world candidate generation"
        )

    endpoint_xy = non_transport_xy[valid_endpoint_idx]
    endpoint_sem = [non_transport_sem[i] for i in valid_endpoint_idx]
    rng = np.random.default_rng(int(open_world_seed))

    origin_xy = []
    destination_xy = []
    origin_sem = []
    destination_sem = []
    pair_keys = []
    seen = set()

    eval_pair_total = len(dt)
    eval_pair_covered = 0

    if include_eval_pairs:
        for row in dt.itertuples():
            op = tuple(float(v) for v in str(getattr(row, "origin", "")).split(","))
            dp = tuple(float(v) for v in str(getattr(row, "destination", "")).split(","))
            if len(op) != 2 or len(dp) != 2:
                continue
            ox, oy = _point_to_meter_xy(op)
            dx, dy = _point_to_meter_xy(dp)
            key = (_round_meter_key(ox, oy), _round_meter_key(dx, dy))
            if key in seen:
                continue
            seen.add(key)
            origin_xy.append((ox, oy))
            destination_xy.append((dx, dy))
            origin_sem.append(_semantic_level1_from_semtypes(getattr(row, "originType", "")))
            destination_sem.append(
                _semantic_level1_from_semtypes(getattr(row, "destinationType", ""))
            )
            pair_keys.append(key)
            eval_pair_covered += 1
            if len(origin_xy) >= target_size:
                break

    if len(origin_xy) < target_size:
        remain = target_size - len(origin_xy)
        quota_base = remain // 4
        quotas = [quota_base] * 4
        for i in range(remain % 4):
            quotas[i] += 1
        counts = [0, 0, 0, 0]
        attempts = 0
        max_attempts = max(10000, remain * 400)
        n_endpoints = len(endpoint_sem)

        while len(origin_xy) < target_size and attempts < max_attempts:
            attempts += 1
            i = int(rng.integers(0, n_endpoints))
            j = int(rng.integers(0, n_endpoints))
            if i == j:
                continue
            ox, oy = endpoint_xy[i]
            dx, dy = endpoint_xy[j]
            dist_km = float(np.hypot(ox - dx, oy - dy) / 1000.0)
            b = _distance_bin_index(dist_km)
            if counts[b] >= quotas[b]:
                continue
            key = (_round_meter_key(ox, oy), _round_meter_key(dx, dy))
            if key in seen:
                continue
            seen.add(key)
            counts[b] += 1
            origin_xy.append((float(ox), float(oy)))
            destination_xy.append((float(dx), float(dy)))
            origin_sem.append(str(endpoint_sem[i]))
            destination_sem.append(str(endpoint_sem[j]))
            pair_keys.append(key)

        # Backfill any remaining quota without bin constraints.
        attempts = 0
        while len(origin_xy) < target_size and attempts < max_attempts:
            attempts += 1
            i = int(rng.integers(0, n_endpoints))
            j = int(rng.integers(0, n_endpoints))
            if i == j:
                continue
            ox, oy = endpoint_xy[i]
            dx, dy = endpoint_xy[j]
            key = (_round_meter_key(ox, oy), _round_meter_key(dx, dy))
            if key in seen:
                continue
            seen.add(key)
            origin_xy.append((float(ox), float(oy)))
            destination_xy.append((float(dx), float(dy)))
            origin_sem.append(str(endpoint_sem[i]))
            destination_sem.append(str(endpoint_sem[j]))
            pair_keys.append(key)

    if len(origin_xy) == 0:
        raise ValueError("Failed to generate open-world candidate pairs")
    if include_eval_pairs and target_size >= eval_pair_total and eval_pair_covered < eval_pair_total:
        raise ValueError(
            "Open-world candidate generation failed to include all evaluation pairs"
        )

    origin_xy = np.asarray(origin_xy, dtype=float)
    destination_xy = np.asarray(destination_xy, dtype=float)
    return {
        "originXY": origin_xy,
        "destinationXY": destination_xy,
        "originSem": origin_sem,
        "destinationSem": destination_sem,
        "pairKeys": pair_keys,
        "evalPairTotal": eval_pair_total,
        "evalPairCovered": eval_pair_covered,
    }


def _estimate_endpoint_popularity(endpoint_xy, poi_index, radius_m=500.0):
    tree = poi_index["nonTransportTree"]
    values = np.zeros((len(endpoint_xy),), dtype=float)
    for i, (x, y) in enumerate(endpoint_xy):
        query = Point(float(x), float(y)).buffer(float(radius_m))
        idx = tree.query(query)
        values[i] = float(len(np.unique(np.asarray(idx, dtype=int)))) + 1.0
    return values


def _build_population_prior_for_candidates(
    origin_xy,
    destination_xy,
    poi_index,
    tau_km=None,
):
    n = int(origin_xy.shape[0])
    endpoint_map = {}
    unique_points = []
    for p in np.vstack([origin_xy, destination_xy]):
        key = _round_meter_key(p[0], p[1])
        if key in endpoint_map:
            continue
        endpoint_map[key] = len(unique_points)
        unique_points.append((float(p[0]), float(p[1])))
    unique_points = np.asarray(unique_points, dtype=float)
    endpoint_pop = _estimate_endpoint_popularity(unique_points, poi_index)
    endpoint_pop = np.clip(endpoint_pop, 1e-9, None)

    origin_pop = np.zeros((n,), dtype=float)
    destination_pop = np.zeros((n,), dtype=float)
    for i in range(n):
        oi = endpoint_map[_round_meter_key(origin_xy[i, 0], origin_xy[i, 1])]
        di = endpoint_map[_round_meter_key(destination_xy[i, 0], destination_xy[i, 1])]
        origin_pop[i] = endpoint_pop[oi]
        destination_pop[i] = endpoint_pop[di]

    dist_km = np.hypot(
        origin_xy[:, 0] - destination_xy[:, 0],
        origin_xy[:, 1] - destination_xy[:, 1],
    ) / 1000.0
    if tau_km is None:
        tau = float(np.median(dist_km))
        tau = max(tau, 0.5)
    else:
        tau = max(float(tau_km), 1e-6)
    prior_raw = origin_pop * destination_pop * np.exp(-dist_km / tau)
    prior_sum = float(np.sum(prior_raw))
    if prior_sum <= 0:
        return np.full((n,), 1.0 / float(n), dtype=float)
    return prior_raw / prior_sum


def _build_bayes_attack_context(
    pairs_csv_path,
    poi_shp_path,
    attack_scope="open_world",
    prior_mode="population",
    open_world_size=5000,
    open_world_seed=2026,
    include_eval_pairs=True,
    distance_decay_tau_km=None,
):
    key = (
        str(Path(pairs_csv_path).resolve()),
        str(Path(poi_shp_path).resolve()),
        str(attack_scope),
        str(prior_mode),
        int(open_world_size),
        int(open_world_seed),
        bool(include_eval_pairs),
        None if distance_decay_tau_km is None else float(distance_decay_tau_km),
    )
    if key in _BAYES_CONTEXT_CACHE:
        return _BAYES_CONTEXT_CACHE[key]

    dt = pd.read_csv(str(Path(pairs_csv_path).resolve()))
    if len(dt) == 0:
        raise ValueError(f"No rows found in {pairs_csv_path}")
    poi_index = _build_poi_index(str(Path(poi_shp_path).resolve()))

    if str(attack_scope) == "closed_world":
        n = len(dt)
        origin_xy = np.zeros((n, 2), dtype=float)
        destination_xy = np.zeros((n, 2), dtype=float)
        origin_sem = []
        destination_sem = []
        pair_keys = []
        for i, row in enumerate(dt.itertuples()):
            op = tuple(float(v) for v in str(getattr(row, "origin", "")).split(","))
            dp = tuple(float(v) for v in str(getattr(row, "destination", "")).split(","))
            if len(op) != 2 or len(dp) != 2:
                raise ValueError(f"Invalid pair row at index {i} in {pairs_csv_path}")
            ox, oy = _point_to_meter_xy(op)
            dx, dy = _point_to_meter_xy(dp)
            origin_xy[i, 0] = ox
            origin_xy[i, 1] = oy
            destination_xy[i, 0] = dx
            destination_xy[i, 1] = dy
            origin_sem.append(_semantic_level1_from_semtypes(getattr(row, "originType", "")))
            destination_sem.append(
                _semantic_level1_from_semtypes(getattr(row, "destinationType", ""))
            )
            pair_keys.append((_coord_key(op), _coord_key(dp)))
        eval_pair_total = len(dt)
        eval_pair_covered = len(dt)
    elif str(attack_scope) == "open_world":
        open_world = _build_open_world_candidate_pairs(
            pairs_csv_path=pairs_csv_path,
            poi_index=poi_index,
            open_world_size=open_world_size,
            open_world_seed=open_world_seed,
            include_eval_pairs=include_eval_pairs,
        )
        origin_xy = open_world["originXY"]
        destination_xy = open_world["destinationXY"]
        origin_sem = open_world["originSem"]
        destination_sem = open_world["destinationSem"]
        pair_keys = open_world["pairKeys"]
        eval_pair_total = open_world["evalPairTotal"]
        eval_pair_covered = open_world["evalPairCovered"]
    else:
        raise ValueError(f"Unsupported attack_scope: {attack_scope}")

    n = int(origin_xy.shape[0])
    if n == 0:
        raise ValueError("No candidate pairs in Bayesian context")

    prior_name = str(prior_mode)
    if prior_name == "uniform":
        priors = np.full((n,), 1.0 / float(n), dtype=float)
    elif prior_name == "population":
        priors = _build_population_prior_for_candidates(
            origin_xy,
            destination_xy,
            poi_index,
            tau_km=distance_decay_tau_km,
        )
    elif prior_name == "empirical":
        eval_counts = {}
        for row in dt.itertuples():
            op = tuple(float(v) for v in str(getattr(row, "origin", "")).split(","))
            dp = tuple(float(v) for v in str(getattr(row, "destination", "")).split(","))
            if len(op) != 2 or len(dp) != 2:
                continue
            k_eval = (_round_meter_key(*_point_to_meter_xy(op)), _round_meter_key(*_point_to_meter_xy(dp)))
            eval_counts[k_eval] = eval_counts.get(k_eval, 0) + 1
        priors = np.array([float(eval_counts.get(k, 0.0)) for k in pair_keys], dtype=float)
        priors = priors + 1e-6
        priors = priors / float(np.sum(priors))
    else:
        raise ValueError(f"Unsupported prior_mode: {prior_mode}")

    priors = np.clip(priors, 1e-300, None)
    log_prior = np.log(priors)

    origin_labels = sorted(set(origin_sem))
    destination_labels = sorted(set(destination_sem))
    origin_label_to_id = {label: i for i, label in enumerate(origin_labels)}
    destination_label_to_id = {label: i for i, label in enumerate(destination_labels)}
    origin_sem_ids = np.array([origin_label_to_id[s] for s in origin_sem], dtype=int)
    destination_sem_ids = np.array(
        [destination_label_to_id[s] for s in destination_sem], dtype=int
    )

    domain_xy = np.unique(np.vstack([origin_xy, destination_xy]), axis=0)
    origin_centers, origin_s0, origin_d_center = _prepare_sageo_sensitive_local(
        origin_xy, poi_index
    )
    destination_centers, destination_s0, destination_d_center = (
        _prepare_sageo_sensitive_local(destination_xy, poi_index)
    )

    context = {
        "originXY": origin_xy,
        "destinationXY": destination_xy,
        "logPrior": log_prior,
        "originSemLabels": origin_labels,
        "destinationSemLabels": destination_labels,
        "originSemIds": origin_sem_ids,
        "destinationSemIds": destination_sem_ids,
        "domainXY": domain_xy,
        "originS0": origin_s0,
        "destinationS0": destination_s0,
        "originDCenter": origin_d_center,
        "destinationDCenter": destination_d_center,
        "sageoLogZCache": {},
        "attackScope": str(attack_scope),
        "priorMode": str(prior_mode),
        "candidateCount": int(n),
        "evalPairTotal": int(eval_pair_total),
        "evalPairCovered": int(eval_pair_covered),
    }
    _BAYES_CONTEXT_CACHE[key] = context
    return context


def _bayes_loglike_exp(points_xy, observed_xy, epsilon_scale):
    d_km = np.hypot(
        points_xy[:, 0] - float(observed_xy[0]),
        points_xy[:, 1] - float(observed_xy[1]),
    ) / 1000.0
    return -float(epsilon_scale) * d_km


def _fmsr_marginal_likelihood(
    points_xy,
    observed_xy,
    epsilon,
    ratios=(0.3, 0.5, 0.7, 1.0),
):
    d_km = np.hypot(
        points_xy[:, 0] - float(observed_xy[0]),
        points_xy[:, 1] - float(observed_xy[1]),
    ) / 1000.0
    ratio_arr = np.asarray(list(ratios), dtype=float)
    ratio_arr = np.clip(ratio_arr, 1e-6, None)
    scales = float(epsilon) * ratio_arr / 2.0
    log_weights = np.full((len(scales),), -np.log(float(len(scales))), dtype=float)
    components = -scales[:, None] * d_km[None, :] + log_weights[:, None]
    return _logsumexp(components, axis=0)


def _sageo_logz(points_xy, domain_xy, epsilon, alpha, beta, s0, d_center):
    d_km = np.hypot(
        points_xy[:, None, 0] - domain_xy[None, :, 0],
        points_xy[:, None, 1] - domain_xy[None, :, 1],
    ) / 1000.0
    s_prime = np.power(np.clip(s0, 1e-12, 1.0), beta * d_center + 1.0)
    l_curve = alpha * np.power(np.clip(s_prime[:, None], 1e-12, 1.0), beta * d_km + 1.0)
    curved_distance = np.maximum(d_km + l_curve, 1e-12)
    scores = np.log(curved_distance) - epsilon * curved_distance
    return _logsumexp(scores, axis=1)


def _get_sageo_logz(context, side, epsilon, alpha, beta):
    cache_key = (str(side), float(epsilon), float(alpha), float(beta))
    cache = context["sageoLogZCache"]
    if cache_key in cache:
        return cache[cache_key]

    if side == "origin":
        points_xy = context["originXY"]
        s0 = context["originS0"]
        d_center = context["originDCenter"]
    else:
        points_xy = context["destinationXY"]
        s0 = context["destinationS0"]
        d_center = context["destinationDCenter"]
    logz = _sageo_logz(
        points_xy=points_xy,
        domain_xy=context["domainXY"],
        epsilon=float(epsilon),
        alpha=float(alpha),
        beta=float(beta),
        s0=s0,
        d_center=d_center,
    )
    cache[cache_key] = logz
    return logz


def _bayes_loglike_sageo(context, side, observed_xy, epsilon, alpha, beta):
    if side == "origin":
        points_xy = context["originXY"]
        s0 = context["originS0"]
        d_center = context["originDCenter"]
    else:
        points_xy = context["destinationXY"]
        s0 = context["destinationS0"]
        d_center = context["destinationDCenter"]

    d_km = np.hypot(
        points_xy[:, 0] - float(observed_xy[0]),
        points_xy[:, 1] - float(observed_xy[1]),
    ) / 1000.0
    s_prime = np.power(np.clip(s0, 1e-12, 1.0), beta * d_center + 1.0)
    l_curve = alpha * np.power(np.clip(s_prime, 1e-12, 1.0), beta * d_km + 1.0)
    curved_distance = np.maximum(d_km + l_curve, 1e-12)
    log_kernel = np.log(curved_distance) - float(epsilon) * curved_distance
    logz = _get_sageo_logz(context, side, epsilon, alpha, beta)
    return log_kernel - logz


def _posterior_semantic_hit(
    context,
    observed_origin,
    observed_destination,
    true_origin_sem,
    true_destination_sem,
    method,
    epsilon,
    topk,
    sageo_alpha,
    sageo_beta,
):
    obs_o = _point_to_meter_xy(observed_origin)
    obs_d = _point_to_meter_xy(observed_destination)
    method_name = str(method)

    if method_name == "sageo":
        loglike_o = _bayes_loglike_sageo(
            context,
            side="origin",
            observed_xy=obs_o,
            epsilon=epsilon,
            alpha=sageo_alpha,
            beta=sageo_beta,
        )
        loglike_d = _bayes_loglike_sageo(
            context,
            side="destination",
            observed_xy=obs_d,
            epsilon=epsilon,
            alpha=sageo_alpha,
            beta=sageo_beta,
        )
    elif method_name == "fmsr":
        loglike_o = _fmsr_marginal_likelihood(context["originXY"], obs_o, epsilon=epsilon)
        loglike_d = _fmsr_marginal_likelihood(
            context["destinationXY"], obs_d, epsilon=epsilon
        )
    else:
        loglike_o = _bayes_loglike_exp(context["originXY"], obs_o, epsilon_scale=epsilon)
        loglike_d = _bayes_loglike_exp(
            context["destinationXY"], obs_d, epsilon_scale=epsilon
        )

    log_post = context["logPrior"] + loglike_o + loglike_d
    norm = _logsumexp(log_post)
    posterior = np.exp(log_post - norm)

    origin_probs = np.bincount(
        context["originSemIds"],
        weights=posterior,
        minlength=len(context["originSemLabels"]),
    )
    destination_probs = np.bincount(
        context["destinationSemIds"],
        weights=posterior,
        minlength=len(context["destinationSemLabels"]),
    )
    k = max(1, int(topk))

    def _hit(probs, labels, truth):
        if len(labels) == 0:
            return 0.0
        kk = min(k, len(labels))
        idx = np.argsort(probs)[-kk:]
        pred_labels = {labels[int(i)] for i in idx}
        return 1.0 if str(truth) in pred_labels else 0.0

    origin_hit = _hit(origin_probs, context["originSemLabels"], true_origin_sem)
    destination_hit = _hit(
        destination_probs, context["destinationSemLabels"], true_destination_sem
    )
    return (origin_hit + destination_hit) / 2.0


def analyse_semantic_bayes_hit_rate(
    file_paths,
    pairs_csv_path,
    poi_shp_path,
    method,
    topk=1,
    max_rows_per_file=None,
    sageo_alpha=2.0,
    sageo_beta=0.5,
    attack_scope="open_world",
    prior_mode="population",
    open_world_size=5000,
    open_world_seed=2026,
    include_eval_pairs=True,
    distance_decay_tau_km=None,
):
    gt_map = _load_ground_truth_pairs(pairs_csv_path)
    context = _build_bayes_attack_context(
        pairs_csv_path=pairs_csv_path,
        poi_shp_path=poi_shp_path,
        attack_scope=attack_scope,
        prior_mode=prior_mode,
        open_world_size=open_world_size,
        open_world_seed=open_world_seed,
        include_eval_pairs=include_eval_pairs,
        distance_decay_tau_km=distance_decay_tau_km,
    )
    rates = []

    for file_path in file_paths:
        epsilon = _extract_epsilon_from_path(file_path)
        file_sageo_alpha = float(sageo_alpha)
        file_sageo_beta = float(sageo_beta)
        total_rate = 0.0
        n = 0
        with open(file_path, "r") as file:
            for line in file:
                if max_rows_per_file is not None and n >= max_rows_per_file:
                    break
                line = line.strip()
                if not line:
                    continue
                result = json.loads(line)
                if str(method) == "sageo":
                    meta = result.get("baselineMeta", {})
                    if isinstance(meta, dict):
                        if "alpha" in meta:
                            file_sageo_alpha = float(meta["alpha"])
                        if "beta" in meta:
                            file_sageo_beta = float(meta["beta"])

                origin = result.get("origin", [])
                destination = result.get("destination", [])
                if len(origin) < 2 or len(destination) < 2:
                    continue
                key = (_coord_key(origin), _coord_key(destination))
                true_sem = gt_map.get(key)
                if true_sem is None:
                    reverse = gt_map.get((key[1], key[0]))
                    if reverse is None:
                        continue
                    true_origin_sem, true_destination_sem = reverse[1], reverse[0]
                else:
                    true_origin_sem, true_destination_sem = true_sem

                shift_pairs = result.get("shiftPairs", [])
                if not shift_pairs:
                    continue
                shift_hits = []
                for shift_pair in shift_pairs:
                    parsed = _parse_shift_pair(shift_pair)
                    if parsed is None:
                        continue
                    shift_origin, shift_destination = parsed
                    hit = _posterior_semantic_hit(
                        context=context,
                        observed_origin=shift_origin,
                        observed_destination=shift_destination,
                        true_origin_sem=true_origin_sem,
                        true_destination_sem=true_destination_sem,
                        method=method,
                        epsilon=epsilon,
                        topk=topk,
                        sageo_alpha=file_sageo_alpha,
                        sageo_beta=file_sageo_beta,
                    )
                    shift_hits.append(hit)
                if not shift_hits:
                    continue
                total_rate += float(np.mean(shift_hits))
                n += 1

        if n == 0:
            raise ValueError(f"No valid records found in {file_path}")
        rates.append(total_rate / n)

    return rates
