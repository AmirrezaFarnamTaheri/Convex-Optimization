# Editorial standards for the course

These rules apply to lecture prose, examples, captions, UI copy, README files, contributor documentation, and review reports. They aim for clear technical writing that respects the subject and the reader.

## Priority order

1. Mathematical, factual, legal, and source accuracy
2. Explicit course conventions and the author's intended meaning
3. The reader's task and the teaching purpose of the passage
4. Existing voice and academic register
5. Clarity, cadence, and economy
6. Stylistic preferences

A style rule never overrides a correct equation, qualification, citation, or required technical term.

## Preserve the useful material

Before editing, read the full section and identify its job. Keep statements that add a definition, assumption, proof step, example, consequence, limitation, citation, instruction, or useful connection.

Prefer deletion when a sentence only repeats the previous point. Do not replace a deleted filler sentence with a new summary that says the same thing. Do not shorten a proof by removing the step that establishes the result.

Preserve lists and tables when their structure helps the reader compare cases, scan definitions, follow an algorithm, or check assumptions. A list of axioms, cases, theorem hypotheses, or solver steps should not become a dense paragraph merely to increase the amount of prose. Use narrative paragraphs to explain why the items fit together.

## Technical prose

- Name the mathematical object and its domain before relying on it.
- Define a symbol at first use unless the course notation table already defines it and the local context makes that convention clear.
- Keep assumptions adjacent to the claim that needs them.
- Separate a theorem from intuition, a proof from a numerical illustration, and a model from its solver.
- Use direct verbs and concrete mathematical nouns. Prefer the actual relationship (maps, spans, bounds, implies, minimizes, constrains) over vague phrases such as “is associated with”.
- Explain a step when the reader could reasonably ask why it follows. Do not narrate elementary algebra line by line when the operation is already clear.
- Use a displayed equation when its structure matters or it will be referenced later. Keep short expressions inline.
- Preserve distinctions such as convex versus strictly convex, feasible versus strictly feasible, bounded versus attained, differentiable versus subdifferentiable, and local versus global.
- Cite the source that supports a nontrivial theorem or borrowed result. Never invent a citation or imply that an unverified reference was checked.

## Patterns to inspect

These are editorial warning signs, not a list of forbidden words. Judge them in context and repair only when they weaken the passage.

- Throat-clearing: “It is important to note”, “It is worth mentioning”, and similar announcements before the actual point.
- Faux insight: announcing a “key takeaway” or “profound insight” that merely restates the preceding sentence.
- Significance inflation: claims that a result is “pivotal”, “groundbreaking”, or “transformative” without a concrete consequence.
- Anonymous authority: “experts say”, “research shows”, or “widely regarded” without a named, relevant source.
- Formulaic contrast: repeated “not X but Y”, “not only X”, or “rather than” constructions when a direct statement would do. Keep contrasts that distinguish genuinely different cases.
- Decorative triplets: three adjectives or clauses added for rhythm instead of meaning. Keep genuine three-part classifications.
- Synonym cycling: replacing a precise term with near-synonyms to avoid repeating it. Repeat the correct term.
- Empty endings: “Overall”, “In conclusion”, or a final sentence that only repeats the section's content.
- Abstract filler: phrases such as “plays a vital role”, “serves as a testament”, or “underscores the importance” when the mechanism or consequence can be stated directly.
- Promotional language: “seamless”, “powerful”, “comprehensive”, “robust”, and similar words when they make a claim less testable. Keep domain terms such as robust optimization, robust regression, robustness, and robust statistics.
- Decorative punctuation and formatting: avoid using an em dash as the default way to join clauses. Do not replace it mechanically; choose a comma, colon, semicolon, parentheses, or a full stop that fits the logic.
- Repeated paragraph shapes, sentence openings, and one-sentence micro-paragraphs that make a technical explanation feel templated.

No single phrase proves poor writing. “Robust”, “key”, “important”, “rather than”, a short sentence, or a three-item list may be exactly right in a particular passage.

## Voice and cadence

Keep the course's academic register. Do not force slang, contractions, fake informality, or a chatty narrator into lecture material.

Vary sentence length where the reasoning calls for it. Group related facts and consequences in the same paragraph when they form one idea. Use short sentences for definitions, warnings, and conclusions when they improve precision. Do not make every paragraph the same length.

Do not turn every action or proof step into a separate sentence if the steps form one continuous derivation. Conversely, do not combine independent cases into a long sentence merely to avoid short sentences.

## Figures, captions, and interface copy

- A caption says what the figure depicts and what the reader should inspect. It must not claim more than the drawing shows.
- Alt text describes the information needed to understand the image. It is not a second essay or a list of visual decoration.
- Widget labels use the mathematical symbol or quantity shown in the adjacent explanation.
- Buttons name the action. Error messages name the failure and the available recovery.
- Avoid marketing language in course navigation and controls. Use the shortest wording that tells the reader where the link goes or what the control does.

## Editing workflow

1. Read the complete passage and the adjacent section.
2. Lock equations, symbols, assumptions, claims, references, links, IDs, and intended learning outcomes.
3. Audit structure before individual words. Check for missing steps, repeated claims, overloaded paragraphs, and lists that should remain structured.
4. Remove filler and unsupported language. Rewrite only when deletion does not preserve the meaning.
5. Check every equation, domain restriction, example, and cross-reference affected by the edit.
6. Read the final passage as a student encountering it for the first time.
7. Run the relevant source and browser checks. Record any check that could not be run.

A clean phrase scan is not an editorial certification. A good edit is the smallest change that improves the passage without changing what it teaches.
