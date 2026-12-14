# MP2 · Rubric
## Ask Your Documents — Scoring Guide

> *For instructors and peer reviewers. Generous grading by design — MP2
> exists to cement W6-W9 via integration, not to gate-keep.*

---

## Scoring philosophy

MP2 is **completion-focused**. A learner who has:

- A working pipeline that runs end-to-end
- 5 sensible Q&A pairs
- An honest reflection

...has passed. Don't penalise rough code, unconventional chunking choices,
or imperfect prompts — those are W11+ concerns. Reward effort, clarity, and
genuine engagement with the material.

The headline rule: **if it works and they understood what they did, award
marks in the Passing or Strong band for each dimension**. Below means
something is genuinely broken or clearly under-engaged. Award 0 when the
dimension meets the Not passing description.

---

## The four dimensions

Score each dimension directly using the mark ranges below. The maximum
marks are 30, 25, 25, and 20, giving a total of 100. Do not apply the
percentage weights again. Describe the strengths in each dimension qualitatively.

| Dimension | Maximum marks | What it measures |
|---|---|---|
| 1. Pipeline works end-to-end | 30 | The script runs; ingest succeeds; ask + validate produce sensible answers |
| 2. Code is reasonably clean | 25 | Logical sections; no dead code; a stranger could read it |
| 3. 5 Q&A pairs are sensible | 25 | Questions span the corpus; answers are grounded; sources are cited |
| 4. Reflection is honest | 20 | Surprises and failures are specific, not generic |
| **Total** | **100** | |

---

## Dimension 1 — Pipeline works end-to-end (30 marks)

| Score | Description |
|---|---|
| **30-25 — Strong** | Pipeline runs without errors. All 5 questions produce sensible answers. Both predefined questions pass the source-match check. Citations are clearly visible in the output. Optionally: Stretch path (hybrid+rerank) implemented. |
| **24-13 — Passing** | Pipeline runs end-to-end. Most questions produce sensible answers. At least 1 of 2 predefined questions passes source-match. Citations are present in some form. |
| **12-1 — Below** | Pipeline runs but has issues — some questions fail, citations missing, or one of the 7 core functions is incomplete. |
| **0 — Not passing** | Pipeline doesn't run, or core functionality (ingest, retrieve, answer) is missing. |

**What to look at:**

- Run `python mp2_rag.py ingest` — does it complete?
- Run `python mp2_rag.py validate` — what do the ✓/✗ markers show?
- Run `python mp2_rag.py ask` and try 2-3 ad-hoc questions
- Check the `mp2_validation.txt` output (if submitted) for the same signals

**Common partial-credit patterns:**

- Pipeline works but doesn't cite sources → award within 13–24 marks, note in feedback
- Pipeline works but chunking is naive (one chunk per file) → award within 13–24 marks if
  answers still work; 1–12 marks if answers are clearly broken from oversize chunks
- One of the 7 functions raises `NotImplementedError` but others work → award within 1–12 marks

---

## Dimension 2 — Code is reasonably clean (25 marks)

| Score | Description |
|---|---|
| **25-21 — Strong** | Code reads top-to-bottom. Functions have docstrings. Section breaks (header comments or clear visual separation). No dead code, no commented-out debugging prints. Consistent style. |
| **20-11 — Passing** | Code is readable. Functions are reasonable. May have minor stylistic issues — extra prints, mild duplication — but a reviewer can follow it. |
| **10-1 — Below** | Code works but is hard to read. No structure. Big walls of code with no separation. Unused variables or functions. Confusing names. |
| **0 — Not passing** | Code is mostly inline at module level, or every function is a single line of `# TODO`, or it's clearly LLM-generated without review. |

**What to look at:**

- Open `mp2_rag.py` and try to read it in 60 seconds. Can you?
- Are there function-level docstrings or comments explaining intent?
- Are the section breaks (visual separators) used?

**Style notes that DON'T cost points:**

- PEP 8 spacing violations (one or two)
- Inconsistent quote marks
- Missing type hints (the starter includes them; some learners may strip them)
- Slightly unusual variable names

**Style issues that DO cost points:**

- `print` debugging statements left in production code
- Commented-out blocks of dead code
- A 200-line `main` function with no decomposition
- Variables named `x`, `tmp`, `data2` without context

---

## Dimension 3 — 5 Q&A pairs are sensible (25 marks)

| Score | Description |
|---|---|
| **25-21 — Strong** | All 5 questions are well-formed. The 3 learner-authored questions span at least 2 different stories. At least one is multi-hop or genuinely hard. Answers are clearly grounded — citations match the actual sources, no hallucination. |
| **20-11 — Passing** | All 5 questions exist. Answers are mostly grounded. Maybe 1-2 questions are too easy (all keyword-match) or all on one story. |
| **10-1 — Below** | Fewer than 5 questions, OR multiple questions clearly produce hallucinated/ungrounded answers, OR all 3 learner questions are trivial variants of the predefined ones. |
| **0 — Not passing** | Learner questions are the template (literally "Replace this with your own question"), or they all error out, or fewer than 3 are present. |

**What to look at:**

- Open `data/learner_questions.jsonl`. Are the 3 questions filled in
  thoughtfully, or are they minimal effort?
- Run `python mp2_rag.py validate` and inspect each question's output:
  does the answer actually cite the expected source?
- Do the questions span the corpus, or are they all about one story?

**Strong-submission signals:**

- One question that's deliberately hard (multi-hop, or a buried detail)
- Questions phrased in different ways (a "who" question, a "what" question,
  a "why" question)
- The learner notes in the reflection which questions were hardest and why

**Weak-submission signals:**

- 3 questions that are just rephrasings of each other
- 3 questions all about the same story
- Questions whose answers are word-for-word the first sentence of a chunk
  (too easy)

---

## Dimension 4 — Reflection is honest (20 marks)

| Score | Description |
|---|---|
| **20-17 — Strong** | All 4 sections present (worked / didn't work / would change / surprise). Each section names a *specific* thing, not a generic one. The surprise is genuinely surprising. The "didn't work" is candid (not humble-bragging). |
| **16-9 — Passing** | All 4 sections present. Mostly specific. May have one generic section ("chunking was tricky") but the others are concrete. |
| **8-1 — Below** | One or two sections missing, OR the reflection is mostly generic ("I learned a lot," "RAG is cool") with no specific observations. |
| **0 — Not passing** | Reflection absent, or it's <100 words of vague praise, or it's clearly LLM-generated boilerplate. |

**What to look at:**

- Are the 4 sections present (worked / didn't / would change / surprise)?
- Can you point to a *specific* technical detail in each?
- Does the "didn't work" section sound real, or like a covering of mistakes?

**Examples of specific (17–20-mark) observations:**

- "I tried 200-char chunks first and answers came back fragmentary;
  bumping to 500 fixed it but made section-boundary chunks blur."
- "HyDE on the Sherlock corpus hurt precision — the LLM's hypothetical answers
  used modern phrasing that didn't match the 1890s narrative style."
- "I assumed the LLM would refuse to answer questions outside the corpus
  but it just made things up; the system prompt mattered way more than I thought."

**Examples of generic (0–8-mark) observations:**

- "RAG is harder than it looks."
- "I learned a lot about embeddings."
- "Next time I'd write better tests."

---

## Numeric totals (out of 100)

| Total | Approximate band |
|---|---|
| **87.5 - 100.0** | Distinction. Strong submission across the board. |
| **75.0 - 87.4** | Pass. Solid work, completes the assignment cleanly. |
| **62.5 - 74.9** | Pass with feedback. Working but rough in 1-2 dimensions. |
| **50.0 - 62.4** | Borderline. Conversation with the learner before final grade. |
| **< 50.0** | Not yet passing. Substantial work missing. |

Total formula (D1–D4 are the marks awarded for each dimension):
```
total = D1 + D2 + D3 + D4
maximum = 30 + 25 + 25 + 20 = 100
```

Record the final total out of 100. Do not convert to a 1–4 scale or
multiply the criterion marks by percentage weights again.

---

## Feedback to give

For every submission, your written feedback should include:

1. **One specific thing the learner did well.** Specific praise reinforces.
   "Your chunking strategy was clean" is OK; "Your decision to detect
   section headers heuristically rather than hard-coding was the right
   call — you spotted that the stories have implicit structure" is better.

2. **One specific thing they could improve.** Specific, actionable.
   "Your reflection was vague" is unhelpful; "Your 'what didn't work'
   section says 'chunking was tricky' — try naming the exact failure
   you saw" is actionable.

3. **One question or observation that opens the door to discussion.**
   Not "good job!" — something like "I'm curious whether you considered
   metadata filtering by story title; did you try it?" Gives the learner
   something to engage with.

Keep total feedback to ~200-400 words. MP2 is a calibration exercise, not
a thesis review.

---

## Common false-positives (don't reward these)

- **Beautiful code that doesn't run.** D1 is worth 30 marks for a reason. If
  `ingest` raises an exception on first run, D1 caps at 12 marks no matter how
  pretty the code.
- **5 perfect Q&A pairs all about one story.** D3 rewards spanning the
  corpus. All-on-one-story caps D3 at 20 marks.
- **A reflection that's 1000 words of LLM-generated philosophising.**
  Read it carefully — if it sounds AI, ask the learner to talk you
  through it. Reflection is the only dimension where length isn't
  signal; specificity is.

## Common false-negatives (don't penalise these)

- **Naive fixed-size chunking.** D2 doesn't grade chunking sophistication
  if the pipeline still works.
- **No Stretch attempt.** Stretch is optional. Don't penalise its
  absence.
- **Code that uses a different style than the reference.** Different
  doesn't mean wrong. If a learner uses classes, list comprehensions,
  or a different file layout — that's fine.

---

*MP2 cements W6-W9. The point is the doing, not the polishing.*
