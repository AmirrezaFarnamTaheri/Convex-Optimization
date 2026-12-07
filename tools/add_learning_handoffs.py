#!/usr/bin/env python3
"""Insert a consistent retrieval/proof/application handoff at the end of each lecture.

The canonical terminal order for every lecture page is

    lecture content -> learning handoff -> site footer

Nothing after the handoff inside <main> is allowed to precede it, and the site
footer must not be emitted before it. The script is idempotent: an existing
handoff is *moved* to its canonical position (its text is preserved, so local
edits are not regenerated away) and a second run changes nothing.

`--check` reports the pages a plain run would rewrite without writing them.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOPICS = sorted((ROOT / "topics").glob("*/index.html"))
PROOFS = {
    '00': [14], '01': [14], '02': [1, 2], '03': [5, 6, 7], '04': [8, 9, 10, 11],
    '05': [3, 4, 5], '06': [12, 13], '07': [23], '08': [14, 22, 24],
    '09': [15, 16, 17, 18, 19, 20], '10': [21, 33, 34, 35], '11': [15, 17],
    '12': [23, 24], '13': [25, 26, 27, 28, 29], '14': [31], '15': [29, 30, 31], '16': [32, 34],
}
BREAK = {
    '00': 'What fails in the normal-equation derivation when the columns of $A$ are linearly dependent, and what object replaces an ordinary inverse?',
    '01': 'Construct a matrix whose singular values make a numerically stable-looking least-squares problem ill-conditioned. Which conclusion survives and which computation becomes unsafe?',
    '02': 'Drop convexity of either the objective or feasible set. Give the smallest example where a local minimum is not global.',
    '03': 'Drop convexity from one set in a Minkowski-sum or projection argument. Which closure property stops being available?',
    '04': 'Drop closedness or pointedness from a cone theorem used in this lecture. Identify exactly which conclusion no longer follows.',
    '05': 'Remove differentiability from the first-order gradient condition. Replace the missing gradient with the correct object and restate the theorem.',
    '06': 'Drop lower semicontinuity in Fenchel–Moreau. Find a proper convex function for which $f^{**}$ closes the missing boundary.',
    '07': 'Make a quadratic objective indefinite. Separate the statements “nonconvex,” “unbounded,” and “computationally hard” instead of treating them as synonyms.',
    '08': 'Replace a positive-definite block in the Schur-complement theorem by a singular PSD block. What range condition becomes necessary?',
    '09': 'Remove Slater strict feasibility. Produce a convex problem where strong duality still holds, and another where a qualification failure matters.',
    '10': 'Set the smooth term’s gradient Lipschitz constant to an unknown or underestimated value. Which proximal-gradient inequality breaks first?',
    '11': 'Change a likelihood parameterization so the objective is no longer concave in the displayed variables. Can a natural-parameter transformation restore convex structure?',
    '12': 'Remove the nonempty-interior assumption from the minimum-volume enclosing ellipsoid theorem. Why can uniqueness or finite volume fail?',
    '13': 'Let the Hessian become singular at the minimizer. Which part of the standard quadratic-convergence proof for Newton’s method disappears?',
    '14': 'Drop full row rank of $A$ in the equality-constrained Newton system. Which reduced matrix loses positive definiteness, and how would a null-space method respond?',
    '15': 'Let one cost coefficient in the positive-orthant barrier example equal zero. Explain why the central-path minimizer in that coordinate ceases to exist.',
    '16': 'Remove bounded subgradients in online gradient descent. Locate the exact inequality where the $O(\\sqrt T)$ regret proof can no longer close.',
}

HANDOFF_OPEN = '<section class="section-card learning-handoff" id="learning-handoff">'
# The handoff block itself (indentation and trailing spaces included, line breaks left
# in place) so that a move never rewrites an unrelated line.
HANDOFF_RE = re.compile(
    r'[ \t]*<section class="section-card learning-handoff" id="learning-handoff">.*?</section>[ \t]*',
    re.S,
)
FOOTER_RE = re.compile(r'[ \t]*<footer\b[^>]*>.*?</footer>[ \t]*', re.S)


def read_source(path: Path) -> str:
    return path.read_bytes().decode("utf-8")


def write_source(path: Path, source: str) -> None:
    path.write_bytes(source.encode("utf-8"))


def existing_handoff(source: str) -> str | None:
    """Return the current handoff block without surrounding blank lines, if any."""
    match = HANDOFF_RE.search(source)
    if not match:
        return None
    return match.group(0).strip("\r\n \t")


def build_handoff(number: str, index: int, newline: str) -> str:
    proof_links = ' '.join(
        f'<a class="tag" href="../../proofs.html#proof-{n:02d}">Proof {n}</a>' for n in PROOFS.get(number, [])
    ) or '<a class="tag" href="../../proofs.html">Proof compendium</a>'
    problem = FIRST_PROBLEM.get(number)
    apply_link = (
        f'<a href="../../{problem["source"]}#{problem["anchor"]}">{problem["title"]}</a>'
        if problem and problem.get("anchor") else '<a href="../../problem-bank.html">Problem bank</a>'
    )
    next_link = '../../index.html'
    next_label = 'Course map'
    if index + 1 < len(TOPICS):
        following = TOPICS[index + 1].parent.name
        next_link = f'../{following}/index.html'
        next_label = f'Lecture {following[:2]}'
    block = (
        f'{HANDOFF_OPEN}\n'
        '<h2>Learning handoff</h2>\n'
        '<p>This is the point to stop rereading and retrieve the argument from memory.</p>\n'
        '<div class="handoff-grid">\n'
        f'<div><h3>Prove it</h3><p>{proof_links}</p><p>Reconstruct the assumptions and the load-bearing inequality before opening the proof.</p></div>\n'
        f'<div><h3>Retrieve it</h3><p><a href="../../problem-bank.html#lecture-{number}">Open this lecture in the problem bank</a>. Keep hints closed on the first attempt.</p></div>\n'
        f'<div><h3>Apply it</h3><p>{apply_link}</p><p>Solve once symbolically or geometrically, then use a numerical or interactive check where the lecture provides one.</p></div>\n'
        f'<div><h3>Break an assumption</h3><p>{BREAK[number]}</p></div>\n'
        '</div>\n'
        f'<p class="continue-link"><a href="{next_link}">Continue to {next_label}</a></p>\n'
        '</section>'
    )
    return block if newline == "\n" else block.replace("\n", newline)


def canonicalize(source: str, handoff: str) -> str:
    """Return `source` with the terminal order content -> learning handoff -> footer.

    Blocks are moved, never regenerated: surrounding whitespace and the handoff text
    itself are preserved, so a second run is a no-op. A page is canonical when nothing
    but whitespace (and, at most, the site footer) follows the handoff inside <main>.
    """
    newline = "\r\n" if "\r\n" in source else "\n"
    main_end = source.rfind("</main>")
    if main_end < 0:
        raise RuntimeError("lecture page has no </main> landmark")

    handoffs = list(HANDOFF_RE.finditer(source, 0, main_end))
    if len(handoffs) > 1:
        raise RuntimeError("lecture page contains more than one learning handoff")
    footers = list(FOOTER_RE.finditer(source, 0, main_end))
    footer = footers[-1] if footers else None

    if not handoffs:
        insert_at = footer.start() if footer else main_end
        return source[:insert_at] + newline + handoff + newline + source[insert_at:]

    hand = handoffs[0]

    # Site footer currently emitted before the handoff: swap the two blocks in place,
    # keeping the whitespace that separated them so no line is rewritten.
    if footer and footer.start() < hand.start():
        return (
            source[: footer.start()]
            + source[hand.start() : hand.end()]
            + source[footer.end() : hand.start()]
            + source[footer.start() : footer.end()]
            + source[hand.end() :]
        )

    # Already terminal? Then only whitespace (and the footer) may follow the handoff.
    tail = source[hand.end() : main_end]
    if footer and footer.start() >= hand.end():
        tail = source[hand.end() : footer.start()] + source[footer.end() : main_end]
    if not tail.strip():
        return source

    # Content still follows the handoff (for example an appendix): move it to the end.
    body = source[: hand.start()] + source[hand.end() :]
    body_main_end = body.rfind("</main>")
    body_footers = list(FOOTER_RE.finditer(body, 0, body_main_end))
    body_footer = body_footers[-1] if body_footers else None
    insert_at = body_footer.start() if body_footer else body_main_end
    return body[:insert_at] + newline + handoff + newline + body[insert_at:]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="report the pages whose terminal order would change instead of writing them",
    )
    args = parser.parse_args(argv)

    changed: list[tuple[Path, str]] = []
    for index, path in enumerate(TOPICS):
        source = read_source(path)
        number = path.parent.name[:2]
        newline = "\r\n" if "\r\n" in source else "\n"
        handoff = existing_handoff(source) or build_handoff(number, index, newline)
        updated = canonicalize(source, handoff)
        if updated != source:
            action = "reordered" if HANDOFF_OPEN in source else "inserted"
            changed.append((path, action))
            if not args.check:
                write_source(path, updated)

    if args.check:
        if changed:
            print("FAIL: terminal order (content -> learning handoff -> footer) is not canonical in:")
            for path, action in changed:
                print(f"- {path.relative_to(ROOT).as_posix()} ({action})")
            return 1
        print(f"OK: {len(TOPICS)} lecture pages end content -> learning handoff -> footer.")
        return 0

    if changed:
        print("terminal order repaired in " + ", ".join(f"{p.relative_to(ROOT).as_posix()} ({a})" for p, a in changed))
    else:
        print(f"terminal order already canonical in all {len(TOPICS)} lecture pages")
    return 0


DATA = json.loads((ROOT / "data" / "problems-index.json").read_text(encoding="utf-8"))
FIRST_PROBLEM: dict[str, dict] = {}
for _problem in DATA["problems"]:
    FIRST_PROBLEM.setdefault(_problem["lecture"][:2], _problem)


if __name__ == "__main__":
    raise SystemExit(main())
