#!/usr/bin/env python3
"""Compile shipped lecture Python snippets and smoke-test the executable optimization examples."""
from __future__ import annotations

import ast
from html.parser import HTMLParser
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


class PythonBlockParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.blocks: list[str] = []
        self._capturing = False
        self._parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() != "code":
            return
        classes = dict(attrs).get("class") or ""
        if "language-python" in classes.split():
            self._capturing = True
            self._parts = []

    def handle_data(self, data: str) -> None:
        if self._capturing:
            self._parts.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "code" and self._capturing:
            self.blocks.append("".join(self._parts).strip() + "\n")
            self._capturing = False
            self._parts = []


def lecture_pages() -> list[Path]:
    return sorted(ROOT.glob("topics/*/index.html"))


def extract_blocks() -> list[tuple[Path, int, str]]:
    found: list[tuple[Path, int, str]] = []
    for page in lecture_pages():
        parser = PythonBlockParser()
        parser.feed(page.read_text(encoding="utf-8", errors="replace"))
        for index, code in enumerate(parser.blocks, start=1):
            found.append((page, index, code))
    return found


def smoke_test(namespace: dict[str, object]) -> None:
    required = {
        "descent_method",
        "backtracking_line_search",
        "newton_step",
        "compare_analytic_center",
        "approximate_newton",
    }
    missing = sorted(required.difference(namespace))
    if missing:
        raise AssertionError("expected optimization example(s) missing: " + ", ".join(missing))

    descent_method = namespace["descent_method"]
    line_search = namespace["backtracking_line_search"]
    newton_step = namespace["newton_step"]
    compare_analytic_center = namespace["compare_analytic_center"]
    approximate_newton = namespace["approximate_newton"]

    q = np.diag([1.0, 4.0])
    f = lambda x: 0.5 * x @ q @ x
    grad = lambda x: q @ x
    hess = lambda x: q
    direction = lambda x: -grad(x)

    x = descent_method(f, grad, direction, line_search, np.array([2.0, -1.0]), tol=1e-8)
    if np.linalg.norm(grad(x)) > 1.1e-8:
        raise AssertionError("generic descent snippet failed quadratic smoke test")

    delta, decrement_sq = newton_step(grad, hess, np.array([2.0, -1.0]))
    if not np.allclose(delta, np.array([-2.0, 1.0]), atol=1e-12):
        raise AssertionError("Newton-step snippet returned the wrong quadratic step")
    if not np.isclose(decrement_sq, 8.0, atol=1e-12):
        raise AssertionError("Newton decrement snippet returned the wrong value")

    analytic = compare_analytic_center(m=40, n=5, seed=7, tol=1e-7)
    values = np.array(list(analytic.values()), dtype=float)
    if not np.all(np.isfinite(values)):
        raise AssertionError("analytic-center comparison produced non-finite output")
    if analytic["solution_distance"] > 2e-4:
        raise AssertionError("gradient and Newton analytic-center solutions disagree")

    for mode in ("full", "reuse", "diagonal"):
        x_mode, history = approximate_newton(
            f,
            grad,
            hess,
            np.array([2.0, -1.0]),
            mode=mode,
            reuse_every=3,
            tol=1e-9,
            max_iter=100,
        )
        if np.linalg.norm(grad(x_mode)) > 1.1e-9:
            raise AssertionError(f"approximate Newton mode {mode!r} failed quadratic smoke test")
        if not history:
            raise AssertionError(f"approximate Newton mode {mode!r} recorded no progress")


def main() -> int:
    blocks = extract_blocks()
    if not blocks:
        print("No language-python lecture snippets found.")
        return 1

    namespace: dict[str, object] = {"np": np}
    for page, index, code in blocks:
        rel = page.relative_to(ROOT)
        try:
            ast.parse(code, filename=f"{rel}#python-{index}")
            exec(compile(code, f"{rel}#python-{index}", "exec"), namespace)
        except Exception as exc:
            print(f"FAIL: {rel} Python block {index}: {type(exc).__name__}: {exc}")
            return 2

    try:
        smoke_test(namespace)
    except Exception as exc:
        print(f"FAIL: lecture Python smoke tests: {type(exc).__name__}: {exc}")
        return 3

    print(f"OK: {len(blocks)} lecture Python snippet(s) compile and executable optimization examples pass smoke tests.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
