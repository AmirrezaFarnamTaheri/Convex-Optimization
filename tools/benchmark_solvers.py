#!/usr/bin/env python3
"""Optional cross-backend benchmark for one well-conditioned convex quadratic.

The script discovers available numerical stacks at runtime; unavailable engines
are reported rather than treated as a failure of the Lite curriculum.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import time


def available(name: str) -> bool:
    return importlib.util.find_spec(name) is not None


def timed(fn):
    start = time.perf_counter()
    value = fn()
    return value, (time.perf_counter() - start) * 1000.0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", type=int, default=80)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    n = max(2, args.size)
    results: list[dict] = []

    if not available("numpy"):
        print("NumPy is required for this optional benchmark.")
        return 2
    import numpy as np

    diag = np.linspace(1.0, 20.0, n)
    q = np.linspace(-1.0, 1.0, n)
    reference = -q / diag

    def residual(x) -> float:
        return float(np.linalg.norm(diag * np.asarray(x) + q, ord=np.inf))

    value, ms = timed(lambda: np.linalg.solve(np.diag(diag), -q))
    results.append({"backend": "NumPy solve", "status": "ok", "milliseconds": ms, "residualInf": residual(value)})

    if available("scipy"):
        from scipy.optimize import minimize
        def scipy_run():
            return minimize(lambda x: 0.5 * np.dot(diag * x, x) + np.dot(q, x), np.zeros(n),
                            jac=lambda x: diag * x + q, method="L-BFGS-B",
                            options={"gtol": 1e-10, "ftol": 1e-14, "maxiter": 1000})
        result, ms = timed(scipy_run)
        results.append({"backend": "SciPy L-BFGS-B", "status": "ok" if result.success else result.message,
                        "milliseconds": ms, "residualInf": residual(result.x), "iterations": int(result.nit)})
    else:
        results.append({"backend": "SciPy L-BFGS-B", "status": "unavailable"})

    if available("jax"):
        import jax
        import jax.numpy as jnp
        jdiag, jq = jnp.asarray(diag), jnp.asarray(q)
        @jax.jit
        def solve_jax():
            return -jq / jdiag
        solve_jax().block_until_ready()  # compile outside timed solve
        value, ms = timed(lambda: solve_jax().block_until_ready())
        results.append({"backend": "JAX JIT closed-form", "status": "ok", "milliseconds": ms,
                        "residualInf": residual(np.asarray(value))})
    else:
        results.append({"backend": "JAX", "status": "unavailable"})

    if available("cvxpy"):
        import cvxpy as cp
        installed = set(cp.installed_solvers())
        for solver in ["OSQP", "CLARABEL", "MOSEK"]:
            if solver not in installed:
                results.append({"backend": f"CVXPY/{solver}", "status": "unavailable"})
                continue
            x = cp.Variable(n)
            problem = cp.Problem(cp.Minimize(0.5 * cp.sum(cp.multiply(diag, cp.square(x))) + q @ x))
            _, ms = timed(lambda s=solver: problem.solve(solver=s, warm_start=False, verbose=False))
            results.append({"backend": f"CVXPY/{solver}", "status": str(problem.status), "milliseconds": ms,
                            "residualInf": residual(x.value) if x.value is not None else None})
    else:
        for solver in ["OSQP", "CLARABEL", "MOSEK"]:
            results.append({"backend": f"CVXPY/{solver}", "status": "unavailable"})

    # Cross-backend result check for every successful run with a residual.
    for row in results:
        r = row.get("residualInf")
        if r is not None and r > 1e-6:
            row["status"] = f"residual-too-large ({r:.3e})"

    payload = {"problem": "diagonal strongly-convex quadratic", "size": n,
               "referenceNorm": float(np.linalg.norm(reference)), "results": results}
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"Problem: {payload['problem']} (n={n})")
        for row in results:
            details = f", {row['milliseconds']:.3f} ms" if "milliseconds" in row else ""
            residual_text = f", residual∞={row['residualInf']:.3e}" if row.get("residualInf") is not None else ""
            print(f"- {row['backend']}: {row['status']}{details}{residual_text}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
