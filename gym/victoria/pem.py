import numpy as np
from geopy.distance import great_circle
from pyproj import Transformer

def choice(shiftLocations,origin,epsilon,k):
    probs = np.array([])
    total = 0 
    for shiftLocation in shiftLocations:
        distance = great_circle((shiftLocation.y,shiftLocation.x),(origin[1],origin[0])).kilometers
        probability = np.exp(-(epsilon*distance)/2)
        total += probability
        probs = np.append(probs,probability)
    probs = probs/total
    #print(probs)
    return np.random.choice(shiftLocations,size=k,p=probs)


def probs(shiftLocations,origin,epsilon,phi):
    probs = np.array([])
    total = 0 
    for shiftLocation in shiftLocations:
        distance = great_circle((shiftLocation.y,shiftLocation.x),(origin[1],origin[0])).kilometers
        probability = np.exp(-(epsilon*distance)/2)
        total += probability
        probs = np.append(probs,probability)
    probs = probs/total
    probs = probs*phi
    return probs


_TO_METER = Transformer.from_crs("EPSG:4326", "EPSG:3857", always_xy=True)
_TO_WGS84 = Transformer.from_crs("EPSG:3857", "EPSG:4326", always_xy=True)


def _to_meter_xy(lon, lat):
    x, y = _TO_METER.transform(lon, lat)
    return float(x), float(y)


def _projected_distance_km(origin, shift_location):
    ox, oy = _to_meter_xy(origin[0], origin[1])
    sx, sy = _to_meter_xy(shift_location.x, shift_location.y)
    return float(np.hypot(ox - sx, oy - sy) / 1000.0)


def projected_distance_km_points(point_a, point_b):
    ax, ay = _to_meter_xy(point_a[0], point_a[1])
    bx, by = _to_meter_xy(point_b[0], point_b[1])
    return float(np.hypot(ax - bx, ay - by) / 1000.0)


def choice_geo_i(shiftLocations, origin, epsilon, k):
    if shiftLocations is None or len(shiftLocations) == 0:
        return None
    if epsilon <= 0:
        return np.random.choice(shiftLocations, size=k)
    probs = np.array([], dtype=float)
    total = 0.0
    for shiftLocation in shiftLocations:
        distance_km = _projected_distance_km(origin, shiftLocation)
        probability = np.exp(-(epsilon * distance_km))
        total += probability
        probs = np.append(probs, probability)
    if total <= 0:
        probs = np.ones(len(shiftLocations), dtype=float) / float(len(shiftLocations))
    else:
        probs = probs / total
    return np.random.choice(shiftLocations, size=k, p=probs)


def sample_planar_laplace_point(origin, epsilon):
    if epsilon <= 0:
        raise ValueError("epsilon must be > 0 for planar Laplace sampling")
    origin_x, origin_y = _to_meter_xy(origin[0], origin[1])
    theta = np.random.uniform(0.0, 2.0 * np.pi)
    radius_km = np.random.gamma(shape=2.0, scale=1.0 / float(epsilon))
    radius_m = radius_km * 1000.0
    noisy_x = origin_x + radius_m * np.cos(theta)
    noisy_y = origin_y + radius_m * np.sin(theta)
    noisy_lon, noisy_lat = _TO_WGS84.transform(noisy_x, noisy_y)
    return float(noisy_lon), float(noisy_lat)


def nearest_candidate(shiftLocations, point_lon_lat):
    if shiftLocations is None or len(shiftLocations) == 0:
        return None
    px, py = _to_meter_xy(point_lon_lat[0], point_lon_lat[1])
    nearest_idx = 0
    nearest_dist = float("inf")
    for i, shiftLocation in enumerate(shiftLocations):
        sx, sy = _to_meter_xy(shiftLocation.x, shiftLocation.y)
        dist = float(np.hypot(px - sx, py - sy))
        if dist < nearest_dist:
            nearest_dist = dist
            nearest_idx = i
    return shiftLocations[nearest_idx]
