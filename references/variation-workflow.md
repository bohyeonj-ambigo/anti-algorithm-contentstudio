# Deliberate variation and repetition checks

Use this integration when generating new hooks or scripts and the user wants fresh copy. The anti-algorithm pass changes creative treatment while the base skill preserves facts, usable structure and evidence discipline.

## Keep facts fixed

Lock the actual audience, verified claims, available footage, audio mode, duration, language, requested count and chosen format. Do not vary business history, credentials, prices, savings, diagnosis, ingredients, timing claims or customer stories to create novelty.

Choose only dimensions the user left open. For example, the same real roofing-proposal brief might open on a highlighted line item, a physical side-by-side comparison or a specific question about scope. Those are framing choices; they are not permission to invent a price difference or accuse a contractor of omitting work.

## Generation pass

1. Identify the viewer's intended takeaway and the brief's most obvious interchangeable treatment without showing a deliberation transcript. Read [creative quality](creative-quality.md) for the usefulness and substantive-variation gates.
2. Compare available recent drafts and choose another grounded entry point or progression. If the current angle is fixed, vary delivery or evidence order instead of changing the subject.
3. Draft the full requested deliverable using the base skill. Develop a useful or intended emotional payoff; every beat earns its runtime. For full scripts, use the [connected-progression lens](creative-quality.md#let-an-answer-make-the-next-beat-useful): answer a current audience need, then develop its justified next question or consequence, closing the central promise. Keep questions implicit where natural; do not force a chain onto every sentence, a standalone hook, source analysis or an unaffected section of a narrow edit. Do not remove required sections or change the number of hooks to make the format look different.
4. Compare substantive treatment: opening mechanism, angle, progression, key detail and ending. A paraphrase of the same script is not a new concept. Exact wording changes alone do not satisfy a request for a new direction.
5. Apply the creative-quality editing pass to the actual copy: check facts, viewer usefulness and substantive variation separately. For voice-led parts, also use [spoken writing](spoken-writing.md) and evaluate naturalness from the actual lines, independently of logical progression. Move production caveats into notes or appropriate sample labels unless the viewer needs the qualification. Preserve material uncertainty and the requested duration constraints. Do not use a mechanical axis-change count or a self-assigned quality label as the verdict.
6. Check literal text overlap when the optional helper is available. A distinct-text result does not establish a new core idea, delivered payoff or useful finished script; correct those independently before recording.
7. Save a local history entry for a reviewed new draft only after the content checks above, when the environment permits it. Return the requested content, not the helper's JSON or a novelty score.

For explicit repetitions, narrow refinements or verbatim quotations, skip the fresh-generation gate. Preserve what the user requested. Do not rewrite source evidence in analysis to make it novel.

## Optional helper

scripts/variation.py is a standard-library Python helper. It selects method labels and checks text; it does not write the script, evaluate its truth or understand its semantic originality.

The creative axes describe methods only:

- opening_shape: question, scene_entry, result_first, task_announcement, dialogue_fragment, concrete_detail.
- story_flow: chronological, demonstration, answer_then_evidence, comparison, question_to_resolution, observation_to_takeaway.
- detail_focus: object, action, decision, constraint, sensory_detail, consequence.
- voice: plainspoken, reflective, conversational, understated.

A dialogue label requires approved dialogue or must be rejected as unsuitable. A sensory-detail label requires a supplied observable detail. None of these labels authorizes invented facts or footage. Keep voice and other choices fixed when the user specified them. If a selected method does not fit, choose a supported one; do not bend the brief to fit a random plan.

Use the CLI's --help for its exact arguments. The plan command reads history and proposes a combination, check evaluates a candidate without saving, and record stores a reviewed new draft's method labels and fingerprints. Tests and examples must use an isolated state directory so they do not pollute real generation history.

From the skill folder, a normal writing session can use:

```sh
python3 scripts/variation.py plan --keep voice=plainspoken > /private-temporary-location/plan.json
python3 scripts/variation.py check --text-file /private-temporary-location/draft.txt
python3 scripts/variation.py record --plan-file /private-temporary-location/plan.json --text-file /private-temporary-location/draft.txt
```

The locations above are placeholders. Create real private temporary input files with the tools available in the host; do not write to that literal placeholder path. Put only the creative spoken or on-screen copy in draft.txt, excluding recurring report headings, framework notes, tables and timing labels. If the actual draft uses another method than the suggested plan, update the plan file to the actual known enum values before recording it. Do not count suggested methods that were discarded as methods used.

Add --state-dir with an isolated directory to any command during tests or demos. The same directory must be used for all three commands. An explicit --state-dir wins over CONTENT_STUDIO_STATE_DIR, which wins over the normal state location. Voice is omitted from a random plan by default; --keep voice=plainspoken locks it, and --include-voice allows random voice selection only if the brief leaves voice open.

The helper uses exit code 0 for a plan, distinct text or a saved record; 1 for exact or near-text repetition; 2 for invalid input; 3 for invalid/unavailable history; 4 for a busy write lock; and 5 when no allowed plan remains. Do not silently reset corrupt history or remove another session's lock. If history cannot be used, report that limitation when material and continue the writing task with conversation history instead of claiming a successful local check.

## Storage and honesty

The helper's default state is local to the current user and package, under the standard local-state directory. It supports an explicit state directory and CONTENT_STUDIO_STATE_DIR for environments that require another location. No upload, provider call or shared dataset is involved.

Only known method labels, timestamps, opaque IDs and text-derived hashes are stored. Raw draft text, briefs and customer details are not retained. The helper needs temporary input files for a draft and selected plan; use the host's normal private temporary storage and remove those inputs when no longer needed.

Local history is bounded to the most recent 500 records, with the most recent 20 plans used for method avoidance. Exact-content checks compare normalized hashes. Near-text checks compare hashed four-word shingles for text of at least eight tokens, using a Jaccard overlap threshold of 0.65. Fingerprint sets are capped at 512 deterministically selected hashes per record. These are bounded text-overlap checks, not semantic paraphrase detection or plagiarism clearance. A model must still review whether the main idea and treatment repeat.

When a required combination exhausts the available alternatives, state the limitation or keep the user-selected combination. Do not invent a freshness guarantee. A fresh installation has no knowledge of drafts made elsewhere. If storage or execution is unavailable, use current-conversation history and say so only when the user asks about repetition coverage or the limitation affects the result.

## Portability fallback

The skill remains usable as Markdown without Python, persistent state or automatic installation. Compare the drafts visible in the conversation, choose a different justified treatment and deliver the content. Never claim that an unavailable helper ran or that another user's answers were checked.
