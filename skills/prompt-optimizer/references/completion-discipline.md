# Completion Discipline

Long-form detail for the `### Completion Contract` section of SKILL.md. Read this when a
run is long, multi-artifact, or orchestrated. The gate, the three rules, and the
exclusions in SKILL.md are authoritative on their own; this file holds the worked cases
and the reasoning.

Merged from `unlazy` (github.com/Leonxlnx/unlazy, MIT) on 2026-08-22. Provenance and the
rejected list are at the bottom.

## The gate, worked

Two conjuncts. A disjunction on "names a quantity" catches every prompt containing a
number, which is why the first draft of this gate was wrong.

**Conjunct 1, enumerable.** The ask names or implies a set the deliverable must cover
completely, or the deliverable will state a count, tally, or percentage that Claude must
**derive** rather than quote.

**Conjunct 2, silent under-coverage is possible.** The set is large enough, or the run
long enough, that a partial answer would still read as complete.

### Fires

| Ask | Why |
|---|---|
| "Go through all 47 skills and tell me which name a missing reference file." | Explicit N, multi-file, a partial sweep looks identical to a complete one. |
| "Which of my hooks lack the loop guard? Check every hook, not just the ones you remember." | Enumerable set; the "not just the ones you remember" is the user pre-empting exactly this failure. |
| "How many cases had Table-1 overrides applied?" | No sweep keyword, but the answer is a derived count. Fires on the second limb of conjunct 1. |
| "Audit every row for missing cannulation timestamps and give me the count." | Sweep plus derived count plus an attachment large enough to hide a gap. |

### Does not fire

| Ask | Why not |
|---|---|
| "Give me 3 options for framing the discussion." | The 3 is a number the user handed you, not one the work discovers. Highest-volume false positive; the exclusion exists for it. |
| "Write a 500-word abstract." | 500 is a length cap. Same exclusion. |
| "Compare all three cannulation strategies." | Enumerable, but the whole set fits in one visible answer; conjunct 2 fails. |
| "Review the whole manuscript." | `manuscript-reviewer` owns coverage via handoff. Never layer a second coverage contract on a specialist's own. |
| "check it — did all 20 slides render?" | A status check. The block already skipped, so the gate never runs. Skip precedence is absolute and a count word cannot override it. |

## Rule 1, the done-condition is the final step

When the gate fires, the block's last numbered `<instructions>` step **is** the countable
done-condition. It replaces the generic verify step that would otherwise be written, so
the typical cost is zero added lines.

Phrase it so a reader of the transcript alone can judge it.

| Weak | Countable |
|---|---|
| "Verify the output is complete." | "All 47 files opened; state the count in the closeout." |
| "Check the references." | "Every reference resolved to a PMID or marked [CITATION NEEDED]; state the resolved/total." |
| "Make sure nothing was missed." | "Each of the 6 organ groups scored; name any group with no source data." |
| "Review thoroughly." | "Every hook read end to end; list each hook and whether the guard is present." |

A done-condition that cannot be counted is a mood, not a condition. If the work genuinely
has no countable end state, the gate should not have fired.

## Rule 2, report audit

Any count, tally, or percentage stated in the deliverable or the closeout is re-measured
at report time from the artifact or the tool output, or labeled unverified. Not recalled
from earlier in the run, and not carried forward from a plan written before the work.

The evidence is stated in the closeout sentence that CLAUDE.md already requires, so this
costs nothing in output. "3 surfaces × 5 files identical" is a measured claim; "everything
is in sync" is not.

**Boundary, do not double-fire.** This rule covers numbers Claude *derived from work done
this session*. Claimed external specifics, doses, prevalence, guideline years, fees,
belong to `fabrication-audit` and the CLAUDE.md citation Hard Rule. A numeric deliverable
should trip one of the two, not both.

## Rule 3, deviation disclosure

Full coverage produces no extra output. Partial coverage must be declared: what was
covered, what was not, and why. Sampling is legitimate; silent sampling is not.

This is the observable half of unlazy's "ignore resource anxiety"; the internal-state
directive is dropped, the consequence is kept. It also replaces its `ABANDON: G<n>` syntax,
which presupposes a gates file and an ID space this skill does not import.

The disclosure appears exactly when the user needs it, which is the point: the discipline
runs in the background and surfaces only on deviation.

## Token economy

Discipline is not maximalism.

- A check is a shell command, not a re-read of everything already written.
- Evidence is the deciding lines, never a full log.
- The contract adds one sharpened step and no standalone boilerplate. If it would push the
  block past the answer it precedes, the ask was trivial and the gate should not have
  fired.
- The sharpened final step does not count toward the block-would-exceed-answer guard,
  which is evaluated against the base block.

## Long-run harness

Detail for SKILL.md's `### Long-Run Harness`. Source: a seven-layer harness prompt
adapted from Karpathy's autoresearch, shared on 2026-10-07
(credited to @beamnxw; original wording theirs, not Karpathy's). Most of it was already
here, so only the gaps were imported.

**Already covered, not re-imported:** baseline before change, one change per round, log
reverted rounds (eval-hillclimb.md); completion checklist with observable evidence
(Completion Contract); plan file as live checklist (standing instructions); ask before publishing,
sending, or spending (standing autonomy rules); save the procedure after a good run
(the feedback loop); effort tiers (standing defaults).

**Imported:**

| Item | Where it lives now |
|---|---|
| Handoff note fields (outputs at paths, stages + check results, decisions + evidence, open issues, one next action); inspect referenced files before trusting status on resume | Harness step 3; standing plan-file rule |
| Check ledger: requirement, pass/fail/unresolved, evidence, correction; missing evidence stays visible; re-run only affected checks | Eval Contract `check` mode |
| Never weaken a check to get a pass | Eval Contract; Rule 13; standing completion rule |
| Before retrying an external write, check whether the first attempt landed | Refine drafting bullet; Rule 13; standing autonomy rules |
| Retry only after changing something relevant; do not repeat a failed approach without a new reason | Refine drafting bullet; harness step 2; eval-hillclimb.md |
| Confirm one known source is readable before a long run | Harness step 1 |
| Partial status with exact remaining work at a blocker or limit | Harness step 4 |
| Prefer the simpler variant when results tie | eval-hillclimb.md |

**Rejected:**

| Item | Why |
|---|---|
| Separate `progress.md`, `checks.md`, `sources/task.md` files | The plan file already carries state; three more files per task is overhead and a second source of truth. The ledger lives in the plan file or the closeout. |
| `{{TASK}}`/`{{SCOPE}}`/`{{LIMIT}}` input template | The block's `<inputs>` and Phase 0 intake already fill these. |
| "Prose alone is not a boundary; configure tool rules" | Already the house position (Dynamic workflows Hard Rule, settings.json denies, Stop hooks). |
| "Report measured usage only" | Narrow; Completion Contract Rule 2 already bars unmeasured numbers. |

## Team runs

Detail for Long-Run Harness step 5. Added 2026-11-29 from three sources fetched that
day: Anthropic's "Building agents: When to fold subagents into your main agent loop"
(2026-10-22), Anthropic's "Safely scaling multi-agent teams with Claude Fable 5.2"
(2026-11-09), and the mattpocock/skills repository. The user's standing rules own when
to delegate; this section only shapes what a team block says. Rows sourced "AMS" were
added 2026-12-02 from "Agent Management Science: The New Science of Managing Agents"
(Lattimer, Chong, Nandi et al., Agent Sciences Research Initiative, 2026-12-01,
https://agent-sciences.org/blog/ams/) and its system specs at
github.com/agent-sciences/systems. Its experiments use small models and at most 25
problems per test, so these rows are priors, not settled results.

| Item | Source | What the block carries |
|---|---|---|
| Split by context, not by problem type | Fold article | Each agent's piece needs little from the rest and returns a compact result. Chained steps stay in one loop, since each handoff is a lossy summary. |
| Brief names what is out of scope | Skills repo | One out-of-scope line per brief, to stop gold-plating. |
| Word cap and a source per finding | Skills repo | The return shape caps length and requires path:line, command output or URL on each finding, so the orchestrator can check it. |
| Validate shared inputs once | Skills repo | A bad path or empty diff fails before the fan-out, not inside every agent. |
| Claim before work; log what landed | Fable post, skills repo | A ledger in the plan file: piece, owner, claimed, landed, check result. |
| One owner per file | Skills repo (the Fable post supports only own-branch pushes and a separate merge job) | Parallel writers never share a file; names two agents both touch are fixed in the brief. Parallel writers never merge, push or send; that happens once, from the orchestrator or the one agent it dispatches for it. |
| "Infeasible" is a prediction | Fable post | Helpers wrote off 47 of 60 targets and the team then finished most. A bounded attempt comes first; an oversized piece is split; set-aside work is revisited. |
| Done is what an outside checker accepts | Fable post | Already the outside-judge rule; restated so an agent's report is never the done signal. |
| Fix rounds go to a fresh agent with the evidence | Skills repo | The repo uses a fresh implementer per ticket and per review-fix round. |
| Generate, search and judge blind | AMS (Finding 1) | Parallel agents in those roles get the inputs only, never the orchestrator's hypothesis or a peer's draft. With eight agents on 25 MathArena problems, pairs giving the same wrong answer rose from 11% working independently to 33% when each read a peer's work every turn. Build work on one chosen candidate stays coupled: one group of ten agents beat two groups of five on 14 of 18 ProgramLab tasks. |
| Only the named output crosses a step boundary | AMS (prover spec) | A downstream agent gets the upstream result, not its transcript or the coordinator's commentary. The prover's explorers saw the proof teams' final findings, never their internal messages. |
| Synthesis keeps disagreements; same-model agreement is one vote | AMS (review-a-draft spec; Finding 1) | The merge step lists where agents disagree instead of averaging it away. Agents on the same model share errors, so unanimity on an unchecked claim is settled by the outside judge, not by the count. |
| Back up to an alternative when the approach is rejected | AMS (prover) | With several viable approaches and an outside judge, the ledger keeps the alternatives found while exploring. When the judge rejects the approach itself, not a local defect, the next round takes the next alternative or re-explores with the ruled-out list. On the 23 hardest ArXivMath problems, independent agents solved 35%, a coupled proof team alone 57%, and exploration plus proof teams plus an independent judge plus backtracking 78%. The three-round escalation to the user is unchanged. |

**Rejected:**

| Item | Why |
|---|---|
| The fold article's three conditions as the only gate for a subagent | Stricter than most coding sessions need. The user's own delegation rules stay, with split-by-context added as a test. |
| A shared SQL database, sandbox VMs, tool-call classifiers | Infrastructure for a 1,000-agent team. The plan-file ledger and the harness's own permission modes cover this surface. |
| Per-skill guards against subagents spawning subagents | The skills repo itself declines them: a prose guard costs tokens on every run and depends on the model obeying it. |
| "Briefs never name file paths" | Written for tickets that sit for days. Briefs here run at once, and exact input paths are a standing rule. |
| Intermittent peer reading as the default (AMS) | Reading a peer's work on 25% of turns kept most of the wrong-answer rise (25% of pairs, against 11% independent and 33% every turn). Blind-then-share is the kept rule. |
| Automated search over team structures (AMS) | The post itself argues that autoresearch alone is unlikely to find structures that generalize; there is nothing to install. |

## Provenance

`unlazy` v2 (github.com/Leonxlnx/unlazy, MIT), fetched 2026-08-22. Its thesis is that
prose cannot enforce prose, and that enforcement belongs in files and hooks.

Its controlled test ran two build tasks across three conditions each. Findings, with the
unfavourable half kept:

- Baselines already shipped zero placeholders and zero console errors, so v1's
  "no TODOs, no stubs" constraints are obsolete against current models.
- Depth arithmetic is fiction: "tree 6" cost 1.0–1.5x "tree 3", never the promised 8x.
  Models treat decomposition depth as a proxy for thoroughness and ignore the multiplier.
- Every *skill* run's final report carried 1–3 wrong numbers; the *baselines* carried
  none. Read straight, that suggests the skill induced the defect through long
  ledger-keeping runs rather than curing a pre-existing one.

Those numbers are single-source and n=6, and are **UNVERIFIED beyond one fetch**. The
report-audit rule here is justified from this surface's own record instead: TITRE batch-3
scored six cases with Table-1 overrides silently unapplied; the monthly drain emailed
itself a success it had not achieved; the Gmail probe returned a confident negative from a
probe that never ran.

## Rejected from the import

| Rejected | Why |
|---|---|
| `GATES.md` artifacts, `gate-check.mjs` | This surface already has a nudge hook, an ARMED Stop hook, a hook harness, a fail-closed lint, and skill-eval. A second unowned enforcement path with no harness is the shape that produced four undetected defects on 2026-08-01. |
| unlazy's Stop hook | Hazardous, not merely redundant. A third Stop hook would contend with the two existing ones for the same turn-ending decision, and the documented runaway (issue 55754) is a loop between exactly these. |
| The Depth Tree as a tree | Planning machinery. SKILL.md's own design-boundary note rejects search and iteration machinery for a one-shot rewriter, and `superpowers:writing-plans` owns decomposition. Only the natural-joints heuristic survives, as one Refine bullet. |
| Solo vs orchestrated mode, the 30-minute subagent threshold | CLAUDE.md owns delegation and is stricter. A softer threshold inside a skill that fires on nearly every turn competes with a Hard Rule. |
| Fresh context per leaf | Harness behaviour a prompt rewriter cannot specify. |
| `ABANDON: G<n>` syntax | Keep the idea, drop the syntax. No ID space without a gates file. |
| "Ignore resource anxiety" | A directive about internal state; SKILL.md already bans that family. Only the observable consequence is kept, as Rule 3. |
| unlazy's numbers inside SKILL.md | Single-source, n=6, and the strongest finding argues against part of the import. Provenance belongs in a provenance log, with both halves. |
| Three visible lines per fire | This merge's own first carrier design, rejected once the governing constraint became minimal added output. |
