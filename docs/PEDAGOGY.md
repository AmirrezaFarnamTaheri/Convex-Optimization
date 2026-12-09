# Teaching and explanation standards

The course should help a reader understand why a result is true, how to use it, and where its assumptions stop applying. Use the sequence below as a planning aid, not a rigid template that every subsection must visibly repeat.

## Concept development

A substantive concept often benefits from this sequence:

1. **Question or intuition.** What problem does the concept solve? What fails without it? Use a geometric or computational picture when one helps.
2. **Formal statement.** Define the object, domain, assumptions, and notation.
3. **Mechanism.** Work through a derivation, example, algorithm, or widget that makes the definition usable.
4. **Limits and connections.** State boundary cases, failure modes, complexity, and links to later material.

A definition may be the clearest opening when the reader needs it. Do not force an anecdote or analogy before a precise statement.

## Cognitive load

- Introduce one main new idea at a time. A subsection may contain supporting definitions when they are needed together.
- Define symbols before relying on them. If a symbol is already in `docs/NOTATION.md`, still make its local role clear when it has more than one course meaning.
- Break long proofs into steps that expose the operation and its justification. Combine elementary algebra when separate lines would add no explanation.
- Interleave theory with worked examples, diagrams, or exercises when they resolve a real obstacle. There is no fixed number of subsections that must separate examples.
- State why a later concept is being introduced when that connection helps the reader. Close the loop when the later lecture uses it.
- Keep prerequisite references precise and navigable.

## Proofs and worked examples

A proof or derivation should make clear:

- the assumptions and domain;
- the statement being proved;
- the representation or technique chosen;
- the nontrivial algebraic or logical steps;
- equality, boundary, and degenerate cases when they affect the result;
- what the result does and does not establish.

A worked numerical example should show enough arithmetic to be checked. A numerical illustration is not a proof of a general theorem. A code example should run and should state its assumptions, tolerances, and solver status.

When a proof relies on a standard result, name it and cite the course location or external source. Do not write “it is easy to see” where the omitted step is likely to be the student's main difficulty.

## Analogies and callouts

Analogies are optional. Use one when it gives the reader a useful mental model, then state where it stops matching the mathematics. Do not repeat an analogy in every section or extend it beyond its valid range.

Use callouts only when their visual treatment changes how the learner should read the material:

- theorem or definition: authoritative statement;
- proof: logical argument;
- example: concrete application;
- solution: worked answer;
- warning: a common misconception or a condition that can fail;
- hint: a first move that does not reveal the result;
- insight: a short consequence worth retaining.

Do not add an insight box to every section or use a callout as a substitute for explanation. General recaps should remain separate from exercises and collapsed when they would otherwise reveal a method too early.

## Exercise design

Exercise prompts should test the stated learning objectives. The current index classifies task form as proof/derivation, formulation, computation, conceptual, or mixed. These labels do not measure difficulty.

A useful bank includes a mix of proof, modeling, calculation, interpretation, and counterexample work where the lecture's content supports it. Do not impose quotas that make an exercise artificial. Cross-lecture problems should name any prerequisites that are not obvious from the course sequence.

Every exercise needs a stable anchor and a complete solution. Hints should give the first productive move without giving away the central result. A solution should explain the reasoning, not only display the final formula.

## Interactive teaching

A widget should let a learner investigate something that a static figure or short calculation cannot show as well: a trajectory, a parameter effect, a degenerate case, a high-dimensional projection, or a counterexample.

Each widget needs:

- a question or task stated in its caption;
- controls whose labels match the mathematical quantities;
- an output that reports a relevant invariant, residual, objective, or feasibility check;
- accessible names and keyboard or exact-input alternatives for essential pointer actions;
- reduced-motion behavior and a static/manual fallback.

A widget that only animates an already clear static picture is not worth maintaining.

## Review from two perspectives

Before merging a substantive lecture change, review it twice.

**Student pass**

- Are prerequisites and symbols clear at the point of use?
- Is the purpose of the result apparent?
- Does the proof expose the step that does the work?
- Can the student tell which conditions are essential?
- Does the example show how to apply the result?

**Mathematical reviewer pass**

- Are all assumptions stated and sufficient?
- Are signs, dimensions, domains, and equality cases correct?
- Are numerical claims supported by a derivation, citation, or reproducible check?
- Does the widget implement the stated math, including degenerate inputs?
- Would the statement remain correct when quoted outside the surrounding paragraph?

Record unresolved questions instead of hiding them in polished prose.
