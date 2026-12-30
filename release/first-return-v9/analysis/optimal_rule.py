"""Exact finite-noise optimal rule d_s(m) and suboptimality gap under the exact-history model."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.optimize import brentq
from scipy.special import ndtr, roots_legendre

L = 1.5
H = 0.035
Q = 12.0 * H
C_EXACT = brentq(lambda t: t * t - 2.0 * t**3 / (3.0 * L) - Q, 0.0, L, xtol=1e-14)
ALPHA_EXACT = np.sqrt(Q / (L * L / 3.0))

REPORTED_NOISE = [
    0.01,
    0.02,
    0.05,
    0.07,
    0.08747344257535218,
    0.12,
    0.15,
    0.20,
    0.25,
    0.30,
    0.35,
]
CURVE_NOISE = [round(x, 6) for x in np.linspace(0.005, 0.35, 70)]
PROFILE_NOISE = [0.01, 0.08747344257535218, 0.35]


def normal_pdf(x: np.ndarray | float) -> np.ndarray | float:
    return np.exp(-0.5 * np.square(x)) / np.sqrt(2.0 * np.pi)


def folded_mae(y: np.ndarray | float, s: float) -> np.ndarray | float:
    if s <= 0.0:
        return np.abs(y)
    return 2.0 * s * normal_pdf(y / s) + y * (2.0 * ndtr(y / s) - 1.0)


def gl_nodes(n: int, edges: list[float]) -> tuple[np.ndarray, np.ndarray]:
    t, w = roots_legendre(n)
    pts: list[np.ndarray] = []
    wts: list[np.ndarray] = []
    for lo, hi in zip(edges[:-1], edges[1:], strict=True):
        if hi <= lo:
            continue
        pts.append(0.5 * ((hi + lo) + (hi - lo) * t))
        wts.append(0.5 * (hi - lo) * w / L)
    return np.concatenate(pts), np.concatenate(wts)


def solve_d_point(m: float, a_s: float, s: float) -> float:
    if m <= 0.0:
        return 0.0
    return float(
        brentq(
            lambda d: d - a_s * (2.0 * ndtr((m - d) / s) - 1.0),
            0.0,
            m,
            xtol=1e-13,
            rtol=1e-13,
        )
    )


def solve_multiplier(s: float, m_nodes: np.ndarray, weights: np.ndarray) -> tuple[float, np.ndarray]:
    def moment_diff(a_s: float) -> float:
        d = np.array([solve_d_point(float(m), a_s, s) for m in m_nodes])
        return float(weights @ (d * d) - Q)

    lo, hi = 0.05, 1.0
    while moment_diff(hi) < 0.0:
        lo = hi
        hi *= 2.0
        if hi > 1e5:
            raise ArithmeticError(f"Failed to bracket a_s at s={s}")
    a_s = float(brentq(moment_diff, lo, hi, xtol=1e-12, rtol=1e-12))
    d_nodes = np.array([solve_d_point(float(m), a_s, s) for m in m_nodes])
    return a_s, d_nodes


def opt_edges(s: float) -> list[float]:
    pts = [
        0.0,
        min(6.0 * s, C_EXACT),
        max(0.0, C_EXACT - 8.0 * s),
        C_EXACT,
        min(L, C_EXACT + 8.0 * s),
        L,
    ]
    return sorted({round(p, 12) for p in pts})


def evaluate_at_s(s: float, n: int) -> dict:
    m_clip, w_clip = gl_nodes(n, [0.0, C_EXACT, L])
    m_lin, w_lin = gl_nodes(n, [0.0, L])
    m_opt, w_opt = gl_nodes(n, opt_edges(s))
    a_s, d_opt = solve_multiplier(s, m_opt, w_opt)
    r_opt = float(w_opt @ folded_mae(m_opt - d_opt, s))
    r_clip = float(w_clip @ folded_mae(m_clip - np.minimum(m_clip, C_EXACT), s))
    r_lin = float(w_lin @ folded_mae((1.0 - ALPHA_EXACT) * m_lin, s))
    q_opt = float(w_opt @ (d_opt * d_opt))
    if abs(q_opt - Q) > 1e-10:
        raise ArithmeticError(f"Budget mismatch at s={s}: {q_opt}")
    if r_opt >= min(r_clip, r_lin):
        raise ArithmeticError(f"Optimality violated at s={s}: {r_opt} vs {r_clip}, {r_lin}")
    return {
        "s": float(s),
        "a_s": a_s,
        "q_opt": q_opt,
        "mae_opt": r_opt,
        "mae_clip": r_clip,
        "mae_linear": r_lin,
        "excess_clip": r_clip - r_opt,
        "excess_linear": r_lin - r_opt,
        "linear_minus_clip": r_lin - r_clip,
    }


def compute_all(n: int) -> dict:
    reported = [evaluate_at_s(s, n) for s in REPORTED_NOISE]
    curve = [evaluate_at_s(s, n) for s in CURVE_NOISE]
    m_grid = np.linspace(0.0, L, 151)
    profiles = {}
    for s in PROFILE_NOISE:
        m_nodes, w_nodes = gl_nodes(n, opt_edges(s))
        a_s, _ = solve_multiplier(s, m_nodes, w_nodes)
        vals = [solve_d_point(float(m), a_s, s) for m in m_grid]
        profiles[f"{s:.6f}"] = {"s": float(s), "a_s": a_s, "d_m": vals}
    return {
        "L": L,
        "harm_budget": H,
        "Q": Q,
        "c_exact": C_EXACT,
        "alpha_exact": ALPHA_EXACT,
        "mae_s0_clip": (L - C_EXACT) ** 2 / (2.0 * L),
        "mae_s0_linear": 0.5 * L * (1.0 - ALPHA_EXACT),
        "reported": reported,
        "curve": curve,
        "m_grid": m_grid.tolist(),
        "profiles": profiles,
    }


def flatten_nums(obj):
    if isinstance(obj, dict):
        for v in obj.values():
            yield from flatten_nums(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from flatten_nums(v)
    elif isinstance(obj, (int, float)):
        yield float(obj)


def main() -> None:
    coarse = compute_all(48)
    fine = compute_all(80)
    max_delta = max(
        abs(a - b) for a, b in zip(flatten_nums(coarse), flatten_nums(fine), strict=True)
    )
    if max_delta > 1e-8:
        raise ArithmeticError(f"Quadrature convergence delta too large: {max_delta}")
    fine["max_grid_change"] = max_delta
    out_path = Path(__file__).resolve().parent / "optimal_rule.json"
    out_path.write_text(json.dumps(fine, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(f"optimal_rule.json written (max_delta={max_delta:.3e})")
    for row in fine["reported"]:
        print(
            f"s={row['s']:.6f} a_s={row['a_s']:.6f} "
            f"opt={row['mae_opt']:.6f} clip={row['mae_clip']:.6f} lin={row['mae_linear']:.6f}"
        )


if __name__ == "__main__":
    main()
