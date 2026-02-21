import argparse

import numpy as np
from pyproj import Transformer

import pem


TO_METER = Transformer.from_crs("EPSG:4326", "EPSG:3857", always_xy=True)


def _radius_km(origin, sampled):
    ox, oy = TO_METER.transform(origin[0], origin[1])
    sx, sy = TO_METER.transform(sampled[0], sampled[1])
    return float(np.hypot(ox - sx, oy - sy) / 1000.0)


def _parse_args():
    parser = argparse.ArgumentParser(
        description="Check Standard Geo-I continuous radius against Gamma(2, 1/epsilon)."
    )
    parser.add_argument("--epsilon", type=float, required=True)
    parser.add_argument("--samples", type=int, default=5000)
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--origin-lon", type=float, default=113.323)
    parser.add_argument("--origin-lat", type=float, default=23.129)
    parser.add_argument(
        "--max-rel-error",
        type=float,
        default=0.08,
        help="Pass threshold for both mean and variance relative error.",
    )
    return parser.parse_args()


def main():
    args = _parse_args()
    if args.epsilon <= 0:
        raise ValueError("epsilon must be > 0")
    np.random.seed(args.seed)
    origin = (args.origin_lon, args.origin_lat)

    radii = []
    for _ in range(args.samples):
        sampled = pem.sample_planar_laplace_point(origin, args.epsilon)
        radii.append(_radius_km(origin, sampled))
    arr = np.array(radii, dtype=float)

    empirical_mean = float(arr.mean())
    empirical_var = float(arr.var(ddof=1))
    theo_mean = 2.0 / args.epsilon
    theo_var = 2.0 / (args.epsilon * args.epsilon)
    mean_rel_err = abs(empirical_mean - theo_mean) / max(theo_mean, 1e-12)
    var_rel_err = abs(empirical_var - theo_var) / max(theo_var, 1e-12)

    print(f"[info] epsilon={args.epsilon}")
    print(f"[info] samples={args.samples}")
    print(f"[info] empirical_mean={empirical_mean:.6f}, theory_mean={theo_mean:.6f}, rel_err={mean_rel_err:.4%}")
    print(f"[info] empirical_var={empirical_var:.6f}, theory_var={theo_var:.6f}, rel_err={var_rel_err:.4%}")
    if mean_rel_err <= args.max_rel_error and var_rel_err <= args.max_rel_error:
        print("[pass] Radius distribution is consistent with Gamma(2, 1/epsilon).")
    else:
        print("[warn] Relative error exceeds threshold; increase samples or inspect implementation.")


if __name__ == "__main__":
    main()
