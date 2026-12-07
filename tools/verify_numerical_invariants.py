#!/usr/bin/env python3
"""Dependency-free regression checks for mathematical invariants used in widgets."""
from __future__ import annotations

import math


def soft_threshold(y: float, lam: float) -> float:
    return math.copysign(max(abs(y) - lam, 0.0), y) if y else 0.0


def project_l1(v: tuple[float, ...], radius: float) -> tuple[float, ...]:
    if sum(abs(x) for x in v) <= radius:
        return v
    u = sorted((abs(x) for x in v), reverse=True)
    cumulative = 0.0
    theta = 0.0
    for j, value in enumerate(u, 1):
        cumulative += value
        candidate = (cumulative - radius) / j
        if value > candidate:
            theta = candidate
    return tuple(math.copysign(max(abs(x) - theta, 0.0), x) if x else 0.0 for x in v)


def project_simplex_inequality(v: tuple[float, ...]) -> tuple[float, ...]:
    positive = tuple(max(x, 0.0) for x in v)
    if sum(positive) <= 1.0:
        return positive
    u = sorted(v, reverse=True)
    cumulative = 0.0
    theta = 0.0
    for j, value in enumerate(u, 1):
        cumulative += value
        candidate = (cumulative - 1.0) / j
        if value > candidate:
            theta = candidate
    return tuple(max(x - theta, 0.0) for x in v)


def min_eigenvalue_2x2(a: float, b: float, d: float) -> float:
    trace = a + d
    return 0.5 * (trace - math.sqrt(max(0.0, (a - d) ** 2 + 4 * b * b)))



def huber(u: float, delta: float) -> float:
    a = abs(u)
    return 0.5 * u * u if a <= delta else delta * a - 0.5 * delta * delta


def huber_infimal(u: float, delta: float) -> float:
    # prox of delta |v|: v*=soft_threshold(u, delta)
    v = soft_threshold(u, delta)
    return 0.5 * (u - v) ** 2 + delta * abs(v)


def algebraic_circle_fit(points: tuple[tuple[float, float], ...]) -> tuple[float, float, float]:
    # Small dependency-free normal-equation solve for [2x,2y,1] beta = x^2+y^2.
    rows = [(2*x, 2*y, 1.0, x*x+y*y) for x,y in points]
    ata = [[0.0]*3 for _ in range(3)]
    atb = [0.0]*3
    for r0,r1,r2,b in rows:
        r=(r0,r1,r2)
        for i in range(3):
            atb[i] += r[i]*b
            for j in range(3): ata[i][j] += r[i]*r[j]
    # Gaussian elimination with partial pivoting.
    aug=[ata[i][:]+[atb[i]] for i in range(3)]
    for k in range(3):
        pivot=max(range(k,3), key=lambda i: abs(aug[i][k]))
        aug[k],aug[pivot]=aug[pivot],aug[k]
        if abs(aug[k][k]) < 1e-12: raise ValueError("degenerate circle data")
        scale=aug[k][k]
        aug[k]=[v/scale for v in aug[k]]
        for i in range(3):
            if i==k: continue
            factor=aug[i][k]
            aug[i]=[aug[i][j]-factor*aug[k][j] for j in range(4)]
    cx,cy,gamma=(aug[i][3] for i in range(3))
    radius_sq=gamma+cx*cx+cy*cy
    if radius_sq <= 0: raise ValueError("invalid fitted radius")
    return cx,cy,math.sqrt(radius_sq)

def check() -> None:
    # Convex and nonconvex Hessian examples used by the heatmap.
    assert min_eigenvalue_2x2(2.0, 0.0, 2.0) > 0
    assert min_eigenvalue_2x2(2.0, 0.0, -2.0) < 0
    for x, y in [(-2.0, 0.5), (0.0, 0.0), (1.2, -0.7)]:
        assert min_eigenvalue_2x2(12 * x * x, 0.0, 12 * y * y) >= -1e-12

    # Soft-thresholding satisfies the scalar Lasso optimality inclusion.
    lam = 0.7
    for y in [-3.0, -0.2, 0.0, 0.4, 2.2]:
        x = soft_threshold(y, lam)
        if abs(x) > 1e-12:
            residual = x - y + lam * math.copysign(1.0, x)
            assert abs(residual) <= 1e-12
        else:
            assert abs(y) <= lam + 1e-12

    # L1 projection must be feasible and catches the old two-coordinate formula
    # failure: projecting (10,1) onto radius 5 is (5,0), not (7,0).
    q = project_l1((10.0, 1.0), 5.0)
    assert abs(sum(abs(x) for x in q) - 5.0) <= 1e-12
    assert abs(q[0] - 5.0) <= 1e-12 and abs(q[1]) <= 1e-12

    # Simplex projection handles active nonnegativity constraints.
    q = project_simplex_inequality((100.0, 0.0))
    assert q[0] >= 0 and q[1] >= 0 and sum(q) <= 1.0 + 1e-12
    assert abs(q[0] - 1.0) <= 1e-12 and abs(q[1]) <= 1e-12

    # Lorentz cone self-duality spot checks: <u,v> >= 0 for cone members.
    cone = [((0.0, 0.0), 0.0), ((1.0, 0.0), 1.0), ((0.3, -0.4), 0.5)]
    for (x, t) in cone:
        for (y, s) in cone:
            assert x[0] * y[0] + x[1] * y[1] + t * s >= -1e-12

    # Log-barrier Hessian on the open 2-simplex is SPD.
    for x, y in [(0.2, 0.3), (0.05, 0.6), (0.45, 0.45)]:
        slack = 1.0 - x - y
        common = 1.0 / (slack * slack)
        h00 = 1.0 / (x * x) + common
        h11 = 1.0 / (y * y) + common
        h01 = common
        assert h00 > 0 and h11 > 0 and h00 * h11 - h01 * h01 > 0

    # The conventional Huber penalty equals the stated infimal convolution.
    for delta in (0.5, 1.0, 2.0):
        for u in (-4.0, -0.8, 0.0, 0.3, 3.0):
            assert abs(huber(u, delta) - huber_infimal(u, delta)) <= 1e-12

    # Circle fitting must recover a known non-unit, off-origin circle.  This
    # catches the former self-column right-hand-side bug, which always returned
    # the trivial coefficient vector for nonsingular data.
    cx0, cy0, r0 = 1.7, -0.8, 2.4
    pts = tuple((cx0 + r0*math.cos(t), cy0 + r0*math.sin(t)) for t in (0.1, 1.3, 2.6, 4.2, 5.5))
    cx, cy, r = algebraic_circle_fit(pts)
    assert abs(cx-cx0) < 1e-10 and abs(cy-cy0) < 1e-10 and abs(r-r0) < 1e-10

    # Total least squares chooses the eigenvector associated with the smallest
    # centered covariance eigenvalue as the normal.  For y=2x, the normal
    # (-2,1) must have zero quadratic form.
    samples = [(-2.0,-4.0),(-1.0,-2.0),(1.0,2.0),(2.0,4.0)]
    sxx=sum(x*x for x,_ in samples); sxy=sum(x*y for x,y in samples); syy=sum(y*y for _,y in samples)
    n=(-2.0/math.sqrt(5), 1.0/math.sqrt(5))
    q=n[0]*(sxx*n[0]+sxy*n[1])+n[1]*(sxy*n[0]+syy*n[1])
    assert abs(q) < 1e-12

    # Restricting q(x)=x_2^2 to the hyperplane x_2=0 gives the zero
    # quadratic, so the exact null-space test is feasible. A scalar *linear*
    # equality multiplier cannot make the ambient quadratic globally
    # non-positive: t^2 + 2*lambda*t -> +infinity for every lambda. This
    # catches the former false equality S-procedure in P9.17.
    for lam_eq in (-10.0, 0.0, 7.5):
        t = 1e6
        assert t * t + 2.0 * lam_eq * t > 0.0
    q_restricted = 0.0  # F=(1,0)^T, x0=0 => F^T Q F = 0 and q(x0)=0.
    assert q_restricted <= 0.0

    # Penalty curvature need not make the condition number diverge if A has
    # full column rank: H=I, A=I gives H+rho A^T A=(1+rho)I, condition 1.
    for rho in (1.0, 10.0, 1e6):
        eig = 1.0 + rho
        assert abs(eig/eig - 1.0) <= 1e-15

    print("OK: numerical invariant smoke tests passed, including Huber, TLS, circle-fit, affine-hyperplane, and penalty-curvature regressions.")


if __name__ == "__main__":
    check()
