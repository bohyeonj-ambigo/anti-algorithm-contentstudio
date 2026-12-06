# Verify writing behavior

These tests cover two different surfaces: Python repeat-checking and model-generated creative work. Passing one does not establish the other.

## Trust-mode regression run

Use trust-regressions.json for focused company-evaluation cases. Give a fresh writer the skill and complete raw case inputs, without prior answers or reviewer findings. Evaluate the actual claim, the available evidence and its status, the customer consequence, and the scope of any competitive comparison. The reasoning map does not require four spoken sections or a closing moral. Review whether repetition pads runtime instead of adding a useful concrete expectation. Assess those separately from spoken voice and curiosity: fluent or coherent copy can still invent a practice or overstate proof. Sample props must not become evidence of real company behavior. Missing facts should lead to essential questions or unresolved placeholders, not invented first-person stories or outcomes. Use the same artifact identity and independent-versus-self-review reporting discipline below; this is maintenance testing, not a required service or full run for every script.

For routing changes, also run the raw routing_request/routing_cases as classification tasks and top_control as its separate generation request. Preserve their distinct output scopes. Check explicit-stage priority, inference from the audience's current decision rather than topic or CTA, appropriate clarification and protection of awareness content from an automatic company-selection pitch.

## Helper tests

From this package folder, run:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p test_variation.py -v
```

These isolated standard-library tests exercise helper behavior. They do not generate or assess scripts.

## Creative regression run

Use creative-regressions.json for the six sparse industry briefs and eight-script scope. It supplies requests, facts, available footage, limits and acceptance criteria, without expected wording. A model or assistant must actually follow SKILL.md to produce the drafts; reading the criteria alone is not a completed run. No paid model service is required by the package.

When verifying narrative-guidance changes, also run the raw requests in boundaries independently. Each boundary has its own duration, audio mode and output scope; do not prepend the industry-script request to it. Check that quiet or nonverbal work stays in its requested mode and that a narrow edit preserves required uncertainty and untouched wording. For full-script cases, inspect the actual beat connections and final promise closure using the connected_progression acceptance criterion. These boundary requests contain no expected model answers. The literal-source boundary checks that analysis preserves incomplete supplied speech and separates its layers instead of rewriting them for naturalness. Give the writer the complete boundary object, including authoritative supplied_layers. Compare actual literal quoted values character for character with those inputs, including punctuation; substring presence is not enough. When an older fixture leaves source punctuation ambiguous, report quotation accuracy UNKNOWN until the inputs are clarified.

1. Record the skill version or content hashes, model/host when known, exact brief and output. Keep generation artifacts outside the installed skill folder and repository. Preserve an earlier run when comparing revisions.
2. Give a fresh writing context only the skill and raw fixture request/cases. Do not give it prior answers, reviewer findings or suggested fixes. Produce complete scripts using the skill normally.
3. Review the actual outputs against the fixture acceptance. Where available and authorized, use a separate reviewer. A writer's own check must not be described as independent. For each case, point to the opening promise and the exact line or proposed action delivering the takeaway. Check facts and production constraints separately from usefulness. Also judge spoken delivery from the actual lines, separately from connected logic: identify clear or unclear referents, concrete wording, redundant explanation and whether any supplied voice or meaningful qualification was preserved. An imagined reading is text review, not recorded delivery or listener evidence. After a spoken-language edit, independently locate the retained answer or illustration, next need and payoff; another example question does not substitute for a delivered answer.
4. Review same-brief alternatives side by side and inspect the full set for repeated central moves. Identify what changed in audience question, useful lesson, evidence, development or payoff. A synonym swap, changed method label or reversed shot order is not sufficient evidence of a different idea.
5. Optionally run the local text helper on creative copy only, using a new temporary --state-dir. Check and record each reviewed draft, then check one exact repeat as a positive control: distinct text returns 0, the repeat returns 1. Do not use normal generation history. Preserve result evidence outside the temporary state, then clean up only the temporary inputs and state created by this run.
6. Report PASS, FAIL or UNKNOWN with reasons and artifact identity. A clear usefulness or semantic-repeat failure remains a failure even if formatting and helper checks pass. Correct material failures and rerun affected cases, followed by the related pair or cross-industry comparison. Do not replace or weaken the brief merely to obtain a passing result.

For a revision comparison, retain the same facts, footage, limits, request and review criteria. State any changed setup or model. This small fixture can show behavior on these cases; it does not prove the instruction change caused an improvement, establish broad industry coverage, measure audience response or guarantee globally unique copy.

These are maintenance tests, not mandatory steps for every ordinary writing request. Test instructions grant no publication, commit, account, paid-processing or messaging authority.
