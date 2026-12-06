# Anti-Algorithm Content Studio

A separate edition of the content-studio skill. It preserves the complete base writing and analysis workflow, then adds an anti-algorithm pass to avoid obvious first treatments, interchangeable phrasing and repeated creative moves.

Version 1.4.0 adds audience-aware funnel routing and a conditional trust-script mode for customers evaluating a company. A short trust script focuses on one concern and connects actual behavior to evidence and the customer's expected experience, without four mandatory spoken sections or a closing benefit recap. It distinguishes company claims from observed proof, limits competitive comparisons to their evidence and does not add an automatic sales CTA. Existing usefulness, connected progression, spoken-language and source-preservation guidance remains in place. This revision does not itself establish trust, conversion or a behavioral PASS.

The original content-studio skill is unchanged. This package installs under a different name, so both can coexist.

## Download and use

Download this repository as a ZIP and extract it. Keep the package together in a folder named anti-algorithm-content-studio.

- In an assistant that supports skill folders, add the anti-algorithm-content-studio folder using that assistant's installation method.
- In an assistant that accepts file uploads, attach SKILL.md and the relevant reference files, then ask it to follow the skill.
- In an ordinary chat, paste SKILL.md as instructions. Its core workflow is self-contained; attach a relevant reference when deeper analysis is needed.

Automatic skill discovery depends on the host application. A Markdown file cannot install itself into every assistant.

## Try it

Write a script:

```text
Use anti-algorithm-content-studio to write a 35-second educational video for a home-repair professional. Topic: a loose cabinet handle. Show the inspection and a gentle repair attempt, avoid guaranteed results and end without a sales CTA. Give me the spoken script, opening text and proposed shots. Use a different supported treatment from the drafts already available to you.
```

Generate hooks:

```text
Use anti-algorithm-content-studio to write five hooks for the following brief. Make them different in mechanism, not just synonyms. Keep the footage and factual claims within what I supply. Include a reusable structure for each hook.

Audience: [recognizable audience or situation]
Topic and takeaway: [brief]
Available visuals and sound: [materials]
Verified facts: [facts]
```

Analyze a reference:

```text
Use anti-algorithm-content-studio to analyze the attached video or supplied transcript. Keep speech, on-screen text, post caption and soundtrack separate. Extract the actual hook, derive a matching placeholder structure and build a reusable template covering the full supplied story. Label anything unobserved or incomplete. Preserve literal evidence; do not rewrite the source to make it novel.
```

Refine a draft:

```text
Use anti-algorithm-content-studio to tighten this script while preserving its meaning, uncertainty and voice. Return the entire revised script and a matching visual plan. Do not add credentials, results or a CTA. Keep the requested refinement narrow rather than changing the concept merely for novelty.

[draft]
```

## Select the intended stage

An explicit stage wins. Otherwise infer it from the audience's awareness, current decision and desired outcome: top introduces a relevant problem or idea, middle helps evaluate methods or options, and bottom evaluates a particular provider. A topic, industry or CTA alone does not decide the stage. Proceed on a safe inference; state a material assumption briefly outside the copy. Ask one focused clarification when the goal is genuinely ambiguous, without requiring funnel terminology. Stage does not impose a length or CTA, and does not override quiet, educational, source or narrow-edit scope.

## Company-evaluation scripts

For bottom-funnel work, [trust scripts](references/trust-scripts.md) focuses on one customer concern: reliability, understood priorities, working experience, success criteria or a meaningful extra action. Use actual practices and available evidence, not generic assurances. When facts are missing, ask for the essential details together or leave explicit functional placeholders. Sample props remain illustrations. Comparisons require current evidence and cannot generalize from one alternative to an entire category.

A production outline can use [customer concern] → [actual company action] → [supporting evidence] → [customer consequence or what to expect]. These are unresolved planning slots and an internal reasoning map, not four required spoken sections or a company claim. A benefit already clear from the process does not need a final moral. Supply a real next step before asking for a conversion CTA; otherwise the script can finish on the supported expectation.

## Package contents

```text
anti-algorithm-content-studio/
  SKILL.md
  README.md
  LICENSE
  THIRD_PARTY_NOTICES.md
  references/
    personal-frameworks.md
    script-workflow.md
    source-analysis-prompt.md
    analysis-calibration.md
    industry-library.md
    anti-algorithm.md
    variation-workflow.md
    creative-quality.md
    spoken-writing.md
    trust-scripts.md
  scripts/
    variation.py
  tests/
    test_variation.py
    creative-regressions.json
    trust-regressions.json
    README.md
```

No private datasets, account credentials or provider subscriptions are included or required. Reference-based video analysis needs media access or user-supplied evidence. Browsing and media capabilities depend on the assistant being used.

## How successive drafts differ

The assistant checks the obvious default, chooses a creative treatment grounded in the brief, and compares it with available prior drafts. It can change an opening mechanism, story flow, detail focus or rhythm while keeping facts, approved voice and filming constraints fixed.

For creative generation, read references/creative-quality.md alongside the appended checks in SKILL.md. A fresh alternative needs a meaningful difference in the question, premise, development, evidence or payoff that the brief supports. Reversed staging, new labels or new wording alone may repeat the same core idea; there is no mandatory number of method axes to change. An explicitly fixed idea or narrow refinement stays fixed.

For spoken copy, [the spoken-writing pass](references/spoken-writing.md) works on complete thoughts rather than synonym substitutions. Useful repeated nouns, signposts, questions and contrast remain available. Necessary conditions and uncertainty stay intact; no short-sentence quota, fabricated casual persona or long-lesson roadmap is imposed. This is an editing aid, not a detector-evasion or human-authorship test.

Sparse briefs can support concrete proposed advice without fabricated business history or outcomes. Production notes and concise SAMPLE labels can keep the spoken copy natural, while any qualification needed to understand a claim stays clear to the viewer. A short script still needs a delivered purpose. Duration is not filled with repeated facts or a description of the test setup; fixed minimums may require an essential missing detail or an explanation outside the copy.

The optional Python helper suggests method combinations and checks text against a local history. It records hashes and method labels rather than raw drafts or briefs. The most recent 500 records support exact and near-text overlap checks; the most recent 20 plans guide method variation. Four-word overlap checking is not semantic originality or plagiarism detection. A human or model still needs to assess whether the treatment repeats.

Check factual grounding, viewer usefulness and substantive variation separately before recording a new draft. A helper acceptance or the assistant's own PASS label does not certify those judgments. The helper implementation and its thresholds are unchanged in 1.4.0.

Without local execution or storage, the same workflow runs as Markdown and uses the current conversation as its available history. It must not claim to remember other sessions or other users' drafts. Fixed user choices, exact source quotations and requested refinements take priority over novelty.

This reduces repetition; it cannot guarantee globally unique copy every time, indefinitely different plans or better audience performance.

Read references/variation-workflow.md and run scripts/variation.py --help for local-history usage. No packages beyond the standard Python library are required. Use an isolated state directory for tests, demos and experiments so they do not become real generation history.

Generated scripts are creative drafts. The skill does not establish repair outcomes, factual claims or audience performance without evidence, and does not grant permission to publish or spend money.

## Maintaining the skill

Use [the testing guide](tests/README.md) and its frozen behavioral briefs when evaluating a revision. Compare complete outputs against the same facts, constraints, promised takeaway and substantive-variation criteria. Unit tests cover the optional helper's mechanics, not finished-copy quality. An exact-repeat control checks literal duplicate detection only. Use independent review when available and authorized, and label self-review honestly otherwise. This maintenance workflow is not a required tool or full-suite run for each writing request. Revision 1.4.0's documentation changes do not themselves establish a behavioral PASS.

## License

You may download and use the skill personally or inside your own business,
including with an AI assistant. You may publish or sell original scripts
created with it. You may not resell, redistribute, mirror or repackage the
skill or its adaptations without prior written permission.

Share the original repository link rather than copies of the skill. Public
hosting still permits viewing and platform-native forks under the hosting
terms; those rights are not overridden by this license.

This is a source-available package with restricted reuse, not an open-source
release. See LICENSE for the complete permissions, exceptions and conditions.

The adapted guidance in references/anti-algorithm.md retains its upstream
license, reproduced in THIRD_PARTY_NOTICES.md. Restrictions on the original
base skill, integration and helper do not reduce those upstream permissions.
Required attribution remains in that notice rather than generated copy.
