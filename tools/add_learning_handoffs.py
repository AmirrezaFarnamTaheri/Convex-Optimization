#!/usr/bin/env python3
"""Insert a consistent retrieval/proof/application handoff at the end of each lecture."""
from __future__ import annotations
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
TOPICS=sorted((ROOT/'topics').glob('*/index.html'))
PROOFS={
'00':[14], '01':[14], '02':[1,2], '03':[5,6,7], '04':[8,9,10,11],
'05':[3,4,5], '06':[12,13], '07':[23], '08':[14,22,24],
'09':[15,16,17,18,19,20], '10':[21,33,34,35], '11':[15,17],
'12':[23,24], '13':[25,26,27,28,29], '14':[31], '15':[29,30,31], '16':[32,34],
}
BREAK={
'00':'What fails in the normal-equation derivation when the columns of $A$ are linearly dependent, and what object replaces an ordinary inverse?',
'01':'Construct a matrix whose singular values make a numerically stable-looking least-squares problem ill-conditioned. Which conclusion survives and which computation becomes unsafe?',
'02':'Drop convexity of either the objective or feasible set. Give the smallest example where a local minimum is not global.',
'03':'Drop convexity from one set in a Minkowski-sum or projection argument. Which closure property stops being available?',
'04':'Drop closedness or pointedness from a cone theorem used in this lecture. Identify exactly which conclusion no longer follows.',
'05':'Remove differentiability from the first-order gradient condition. Replace the missing gradient with the correct object and restate the theorem.',
'06':'Drop lower semicontinuity in Fenchel–Moreau. Find a proper convex function for which $f^{**}$ closes the missing boundary.',
'07':'Make a quadratic objective indefinite. Separate the statements “nonconvex,” “unbounded,” and “computationally hard” instead of treating them as synonyms.',
'08':'Replace a positive-definite block in the Schur-complement theorem by a singular PSD block. What range condition becomes necessary?',
'09':'Remove Slater strict feasibility. Produce a convex problem where strong duality still holds, and another where a qualification failure matters.',
'10':'Set the smooth term’s gradient Lipschitz constant to an unknown or underestimated value. Which proximal-gradient inequality breaks first?',
'11':'Change a likelihood parameterization so the objective is no longer concave in the displayed variables. Can a natural-parameter transformation restore convex structure?',
'12':'Remove the nonempty-interior assumption from the minimum-volume enclosing ellipsoid theorem. Why can uniqueness or finite volume fail?',
'13':'Let the Hessian become singular at the minimizer. Which part of the standard quadratic-convergence proof for Newton’s method disappears?',
'14':'Drop full row rank of $A$ in the equality-constrained Newton system. Which reduced matrix loses positive definiteness, and how would a null-space method respond?',
'15':'Let one cost coefficient in the positive-orthant barrier example equal zero. Explain why the central-path minimizer in that coordinate ceases to exist.',
'16':'Remove bounded subgradients in online gradient descent. Locate the exact inequality where the $O(\\sqrt T)$ regret proof can no longer close.',
}

data=json.loads((ROOT/'data/problems-index.json').read_text())
first={}
for pr in data['problems']:
    first.setdefault(pr['lecture'][:2], pr)

for i,path in enumerate(TOPICS):
    s=path.read_text()
    if 'id="learning-handoff"' in s:
        continue
    num=path.parent.name[:2]
    proof_links=' '.join(f'<a class="tag" href="../../proofs.html#proof-{n:02d}">Proof {n}</a>' for n in PROOFS.get(num,[])) or '<a class="tag" href="../../proofs.html">Proof compendium</a>'
    pr=first.get(num)
    apply_link=(f'<a href="../../{pr["source"]}#{pr["anchor"]}">{pr["title"]}</a>' if pr and pr.get('anchor') else '<a href="../../problem-bank.html">Problem bank</a>')
    next_link='../../index.html'
    next_label='Course map'
    if i+1 < len(TOPICS):
        nxt=TOPICS[i+1].parent.name
        next_link=f'../{nxt}/index.html'
        next_label=f'Lecture {nxt[:2]}'
    handoff=f'''\n<section class="section-card learning-handoff" id="learning-handoff">\n<h2>Learning handoff</h2>\n<p>This is the point to stop rereading and retrieve the argument from memory.</p>\n<div class="handoff-grid">\n<div><h3>Prove it</h3><p>{proof_links}</p><p>Reconstruct the assumptions and the load-bearing inequality before opening the proof.</p></div>\n<div><h3>Retrieve it</h3><p><a href="../../problem-bank.html#lecture-{num}">Open this lecture in the problem bank</a>. Keep hints closed on the first attempt.</p></div>\n<div><h3>Apply it</h3><p>{apply_link}</p><p>Solve once symbolically or geometrically, then use a numerical or interactive check where the lecture provides one.</p></div>\n<div><h3>Break an assumption</h3><p>{BREAK[num]}</p></div>\n</div>\n<p class="continue-link"><a href="{next_link}">Continue to {next_label}</a></p>\n</section>\n'''
    idx=s.rfind('</main>')
    if idx<0: raise RuntimeError(path)
    s=s[:idx]+handoff+s[idx:]
    path.write_text(s)
print(f'learning handoffs inserted in {len(TOPICS)} lecture pages')
