# prompt-optimizer version history

Provenance log. Split out of `SKILL.md` 2026-07-24 (Opus 5 migration, progressive
disclosure). Entries are historical records, reproduced verbatim: they describe what a
past pass did and are NOT current instructions. Do not edit a past entry to match
current behavior.

## Short answers get the card (2027-01-01, v2027.1.2)

The skip category "block longer than the answer" is gone from the skill, the nudge and the Stop hook's message. It dated
     from when the whole block was printed. Once the block went to a file, the rule excused most chat answers from the
     card. The claim check now accepts a passed line that says a test caught a deliberately wrong version, copy, variant,
     stub or change, and quotes that failure. `references/eval-hillclimb.md` gains "Controls that invalidate a run when
     skipped".

## Card in place of the block, result lines, claim check (2027-01-01, v2027.1.1)

The full block is written to a file and the reply opens with a three-line card, 75 words at most. Each `<eval>` check
     gets one result line in the closeout, and a pass quotes its real output. `hooks/check_claims.py` compares those
     lines with the session record. The schema, triggers, skips and question counts are unchanged.
     Tried and left out: a closing step that guessed the next five messages and did the safe ones. On real sessions
     kept aside it cut the share of next messages still needed by 2.4 points (95% interval -1.6 to 7.3), and the
     guesses missed the real message in 39 of 60 jobs. Also left out: a second model reading each reply in the Stop
     hook, which sent back 22 of 68 true replies and took about 5 seconds each time.

## Setup-Recommender handoff removed (2026-12-23, v2026.12.23)

The Setup-Recommender Handoff section and `references/setup-recommender.md` are gone. They handed off to a skill from
     a separate plugin, and 90 days of the author's sessions never called it. The gotcha row on when to show the block
     contradicted the Output Rule and now agrees with it. No change to firing, the skip list, the schema, the question
     counts or the hooks.

## Score-blind reviser guard (2026-12-20, v2026.12.20)

One bullet added to "Guards against gaming the eval" in `references/eval-hillclimb.md`: the reviser in a
     review-and-revise loop never sees or chases the judge's score, and the loop never rewards cutting a limitation.
     Source: PaperOrchestra (arXiv 2604.05018). Test: one manuscript Discussion, 2 revise rounds, 12 blind Opus
     pairwise judgments in both orders, 0 order flips; judge-counted overclaims 3.75 at baseline, 3.1 for the
     score-visible loop, 0.1 for the score-blind loop with a claim-strength veto. One manuscript and same-model
     judges, so the size of the gain is not established. No change to firing, the skip list or the hooks.

## Plan Step, Scope and Check Lines (2026-12-17, v2026.12.17)

From Anthropic's post "Rethinking Claude Code best practices" (claude.dev). Plan Step (Rule 16): on Large-build work
     only, after intake, the skill calls EnterPlanMode and presents the plan through ExitPlanMode so edits are held
     until the user approves; unattended runs write the plan to a plan file and proceed. Scope and Check Lines
     (Rule 15): `<goal>` names what stays untouched, the wrong reading ruled out, and checks written as a user would
     run them; a blocker is reported. Capitalised emphasis outside the trigger and skip sections is now plain
     sentences. No change to firing, the skip list or the hooks. Test: 30 runs, 5 tasks, 3 variants, two blind
     graders; every variant surfaced all planted traps (22 of 22), so no measured gain. The Plan Step is not yet
     verified on a live large task.

## Goal-shaped block, Large-build tier, gap floor (2026-12-11, v2026.12.11)

From Anthropic's post on unhobbling agent harnesses (claude.dev, 2026-12-08) and a prompt audit. `<instructions>`
     becomes `<goal>`: ends only on small tasks; numbered stages, stage checks and loops with stop rules by default on
     large or multi-stage deliverables. `<critical>` is removed and `<goal>` leads with the hardest constraints.
     Test: 30 runs on Claude Opus, 5 tasks, 3 variants; hidden-test score 39/40 in every arm; blind judges' mean rank
     2.6 for the goal block against 4.1 for the prior block, 8 ranks per arm (small n). Phase 0 gains a Large-build
     channel (3 to 15 questions), a gap floor and "Coverage before count", after a review of 13 real under-asked
     cases: 5 began with no question, and 8 asked 3 to 5 questions that never covered the missing kind of information.
     An outside-model critic pass then fixed the Document and Large-build overlap, question-count precedence (user
     override, gap floor, matrix), the Depth Pass channel list and the Order dimension's scope. The Stop hook accepts
     `<goal>` and still accepts `<instructions>`. Rules cut to an index.

## AMS team rules, confirm-run hillclimb, Harness² contrast (2026-12-02, v2026.12.2)

From the Agent Management Science post (Agent Sciences Research Initiative, 2026-12-01,
     agent-sciences.org/blog/ams/) and its system specs. Long-Run Harness step 5 and Rule 13: agents that
     generate, search or judge in parallel run blind, only the named output crosses a step boundary, a
     synthesis keeps disagreements, agreement among same-model agents counts as one vote, and when a judge
     rejects the approach itself the next round takes the next alternative, which the block names. Eval
     Contract, Rule 12 and `references/eval-hillclimb.md` loop step 4: a kept change survives a confirm run
     on fresh replicates (beyond one standard error) with one discriminating case predicted first.
     `references/completion-discipline.md` Team runs gains four kept and two rejected rows.
     `references/eval-hillclimb.md` also gains "Contrast and lever choice", ported as rules from Google
     Research's Harness² (2026-11-30). No change to firing, the skip list or either hook.

## Team-run step in the Long-Run Harness (2026-11-29, v2026.11.29)

From three sources read on 2026-11-29: Anthropic's fold-subagents article, Anthropic's Fable 5.2 1,000-agent
     post and mattpocock/skills. Long-Run Harness gains step 5 (team run: split by context, out-of-scope
     line, one owner per file, claim-and-landed ledger, "infeasible" is a prediction). Eval Contract: a check
     must be seen to fail on the fault and take expected values from an independent source; design
     comparisons read which cases flipped and repeat each case. Rule 13 names the team step.
     `references/completion-discipline.md` gains "Team runs" with kept and rejected items;
     `references/eval-hillclimb.md` gains the flipped-cases line. No change to firing, the skip list or
     either hook.

## Nudge hook: peer and side-session openings, opening-only legacy markers (2026-11-27, v2026.11.27)

HOOK AUDIT (2026-11-27): transcripts showed the nudge firing on cross-session peer messages and side-session
     hand-offs, which the marker list did not cover. `hooks/harness_event.py` gains the two openings and a payload-origin
     check (peer or task-notification origin, compaction-summary flag); the three markers that matched anywhere in a prompt
     (system notification, task notification, local-command output) now match only at the opening, so a person quoting one
     mid-message still gets the nudge. No change to the skill body, the skip list or the Stop hook.

## Closeout rule follows standing instructions; one receipt line (2026-11-16, v2026.11.16)

SKILL AUDIT (2026-11-16): Rule 8 said "1–2 sentences, always" and contradicted a standing three-line closeout
     (Result, Proof, Open); it now defers to the user's closeout format and falls back to 1–2 sentences.
     Rule 11 names the single merged receipt line in place of the two separate lines. The same release adds the nudge hook's
     harness-event filter and short-prompt test ordering and the Stop hook's wider transcript read window;
     the skip list and the Stop hook's block logic are unchanged.

## Human turns only, follow-ups fire, assumptions replace the goal line (2026-11-14, v2026.11.14)

PROMPT AUDIT (2026-11-14): from a 50-session transcript audit and the owner's picks (P1 A, P2/P3 A, P4 B, P5 status quo).
     Evidence: 130 Stop blocks read "prompt-optimizer block missing", and only 32 of them followed a human prompt;
     94 of the 130 were answered by a one-line skip statement; the nudge was injected 1,034 times, many on
     non-human turns. An eval tally reached the closeout in 19 of 184 block turns. `/goal` was offered 27 times
     and typed 0 times. The owner's instruction of 2026-11-14, "ensure prompt optimizer runs on nearly all MY own
     prompts", reverses the earlier "first response per task only" gotcha for follow-ups of 25 words or more.
     Changes: (P1) both hooks treat subagent hand-backs, task notifications, compaction summaries,
     scheduled-task starts, `<side-sessions-event>` and `<ci-monitor-event>` as non-human; new markers are
     matched on the first ~400 characters only, so a human quoting one mid-message still fires; the Stop hook
     also allows when the entry that started the turn is non-human. The skill fires on every human-typed prompt
     except the hard skips; the continuation skip narrows to pure continuations and micro-edits under 25 words;
     a follow-up of 25 words or more fires and its block compiles the decisions into the working spec; the Stop
     hook's miss set widens from ">40 words with a content verb" to any human prompt of 25 words or more that is
     not a hard skip (all fail-open paths kept; a continuation skips only under 25 words); the nudge also
     suppresses a bare "continue" or "resume". (P2/P3) schema gains `<assumptions>` after `<instructions>`;
     `<suggested_goal>`, the Goal Handoff section and Rule 7 are removed (Rule 7 is kept as a retired stub so
     rule numbers stay stable); `<instructions>` keeps only steps that add to the user's words; `<eval>` goes
     from 2-5 to 1-3 checks, run as the last step, tally in the closeout's Proof line; memory-derived items are
     listed in `<assumptions>` (the penalty arithmetic is unchanged); a delegated block plus exact paths is the
     agent's brief; a turn under 25 words gets a block only for new substantive work. (P4) Phase 0.D and
     `question-banks.md` gain the research, then options A / B / status quo, then ask order; Phase 0.C scoring
     and the matrix are untouched. `examples.md` blocks now use the new schema. SKILL.md went from 699 to 679 lines.
     Tested: `hooks/tests/prompt_optimizer_hook_fixtures.py` (51 checks, 0 failures, after a review caught the nudge using its bare-continuation pattern before defining it, which silenced every short prompt; the pattern now sits above its use and five short-task controls guard it: the four non-human payload
     shapes plus the two event tags, quoted-marker controls, 24 vs 25 word boundary, fail-open paths);
     `lint_agents.py --skill` 0 errors; `sh -n` on both hooks. Runner test: eight fresh Sonnet runners read the edited skill from disk, one prompt each (new document
     task, 46-word follow-up with decisions, bare "continue", micro-edit, subagent hand-back, standing-system
     change, chat methods question, status check); a script graded the output files 29 of 29 (fire or skip as
     expected, `<assumptions>` present, no goal line, a judge named, 1-3 checks, options before any edit on the
     standing-system case). Not tested: a live `<side-sessions-event>` or `<ci-monitor-event>` payload (none
     found in 60 transcripts), block quality on Opus runners, and the pinned hashes in
     `workflows/_tests/hook-test.sh`, which already failed 10 of 53 before this change and were not re-cut.

## Routing fixes 111-113 (2026-10-16b)

ROUTING FIXES (2026-10-16b): resolves skill-observations 111, 112, 113 (open since the
     depth-pass test). (111) Refine stop rule (d) now says a capped input becomes an
     `<inputs>` placeholder carrying its assumption (`NAME: description (assumed: X)`) and
     adds no question of its own; Phase 0.D states the precedence: user override, then the
     matrix count, then any capped-stop question. (112) Repo and file-edit tasks (skill
     edits, bug fixes, config changes, push) are Document channel, in the channel table and
     below it. (113) Handoff selector gains a visual-deliverable row (the installed visual-design skill),
     and PRESENTATION tasks carry the two fixed prose lines (Phase 0.A, Refine, Rule 10).
     Test: 25 cases (15 from the 2026-10-16 harness + 10 new real prompts, each new case
     run twice), Sonnet runners on this skill vs a control runner set on the pre-edit
     skill, pre-registered programmatic grader (`grade2.py`), train/held-out split.
     Target checks, control -> candidate, train / held-out: 111 assumption marker 2/4 ->
     4/4 and 1/2 -> 2/2 (question-count precedence was already 6/6 on both, so (111) writes
     down existing behavior and fixes the marker only); 112 Document channel + goal gate
     3/6 -> 6/6 and 0/2 -> 2/2; 113 handoff 0/5 -> 5/5 and 0/4 -> 4/4, prose lines 1/5 ->
     5/5 and 0/4 -> 2/4 (the two misses classed the task CODE, not PRESENTATION). Old
     checks 155/164 -> 153/164 and 96/99 -> 95/99, all of the drop on the size-vs-real-block
     check that Sonnet runners fail on any skill; mean block length +12% (the goal line and
     the two prose lines). Cost to know: terse repo asks now fall in the Document cell, so
     question counts rose by 3 on three of the five repo cases (2 -> 5, 2 -> 5, 1 -> 4); a user override still gives 0.
     Not tested: the clause that an open matrix slot goes to the capped input first.
     Skip and fire semantics unchanged, so no hook change.

## Depth Pass + outside judge (2026-10-16)

DEPTH PASS (2026-10-16): from Rieseberg's "How to be more ambitious" essay and its
     four-question "deeper, not bigger" prompt. New `### Depth Pass` content gate (expert
     move, rawest material, methods and instruments, outside judge; premise test and
     specific hard target when called for; answers shown above the block only on an
     explicit cue), an outside-judge clause in Eval Contract `check` mode with the
     `— judge:` marker, the outcome-as-verb line in the Alignment dimension, the
     no-role-play wording for `<role>`, and Rule 14. Chosen from a 60-day transcript
     audit: 47% of evals had no outside judge. Kept/rejected table and the audit numbers
     in references/depth-pass.md. Skip and fire semantics unchanged, so no hook change.

## Long-Run Harness (2026-10-07)

LONG-RUN HARNESS (2026-10-07): imported the gaps from a Karpathy-autoresearch-inspired
     seven-layer harness prompt. New `### Long-Run Harness` content gate (preflight,
     bounded steps, handoff note in the plan file, partial stop), a check ledger and a
     no-weakening rule in Eval Contract `check` mode, a retry/idempotent-write clause in the
     Refine drafting bullet, Rule 13, and a simpler-on-tie line in eval-hillclimb.md.
     Kept/rejected table in completion-discipline.md. Skip and fire semantics unchanged,
     so no hook change.

## Eval Contract + hillclimb default (2026-09-28)

EVAL CONTRACT (2026-09-28): added a required `<eval>` element to the block schema and an
     Eval Contract section, from Anthropic's "Automating eval design and hillclimbing" post.
     `check` mode (2–5 pass/fail checks, tally stated at closeout) runs on every task;
     `hillclimb` mode (real-use cases, programmatic or checklist grader, train/test split,
     one change per round, keep only when both sets improve, stop after 2–3 flat rounds,
     root-cause sort at the stall) is the default on repeatable surfaces and Workflow runs.
     New `references/eval-hillclimb.md` holds the protocol; Rule 12 states it. The Stop
     hook checks only for the block's presence, so no hook change; Skip and fire semantics
     unchanged. Description trimmed to stay under the 1024-char chat-upload limit.

## Reviewer-ordering rows added (2026-09-13)

REVIEWER ORDERING (2026-09-13): added two rows to the Phase 0.A Handoff selector — a
     manuscript-class draft (manuscript, abstract, grant narrative, reviewer response,
     IRB free text, cover letter) routes to `academic-writing-reviewer` if present, then
     writing-anti-ai; a message-class draft (email, memo, Slack/chat reply, handoff note,
     README, executive summary) routes to `casual-writing-reviewer` if present, then
     writing-anti-ai. New Rule 11 states the ordering explicitly. Both rows say "if
     present" because the two agents are not part of the public fork. No Skip-list change,
     no schema change, no hook change; firing is unaffected.

## Craft line added to Refine (2026-09-12)

CRAFT LINE (2026-09-12): added a second fixed line to the WRITING/COMMUNICATION/DOCUMENT
     `<instructions>` block, alongside the existing mannered-prose line — "Lead with the
     point; open each sentence on what the reader already holds and end it on the new item;
     gloss every term of art for the named reader; prefer the short everyday word." Also
     added one clause to the model-agnostic technique list in Drafting `<role>`/
     `<instructions>`: name the reader's expertise so the gloss rule has a target (curse of
     knowledge: the writer cannot see what the reader lacks). Source: the writing-craft
     canon (Orwell, Williams, Zinsser, Pinker, MWDEU, the Economist Style Guide) distilled
     2026-09-12, the author's local distillation file. No trigger, Skip, schema, or hook semantics
     changed; the three-way hook sync is therefore untouched, confirmed by grepping both
     hook files for "mannered" (no matches — neither hook mirrored the drafting lines
     before this change, so neither needed an edit now).

## Header notes moved from SKILL.md (2026-09-03)

PROGRESSIVE DISCLOSURE (2026-07-24, Opus 5 migration): the Phase 0.E question banks, the
     worked examples, and the version history moved verbatim to references/. The Skip list,
     the trigger rules, the closed schema, the channel x score matrix, and the handoff
     selector all STAYED in this file, so the THREE-WAY same-change-set contract above is
     unaffected and the two hooks' pointer comments still resolve correctly.

UNLAZY MERGE (2026-08-22): added the Completion Contract (a CONTENT gate that shapes
     an already-fired block and never affects firing) plus references/completion-discipline.md;
     removed the duplicate /goal CTA rendering; and fixed the tiebreaker's SACRED list, which
     omitted the background-task skip that declares itself SACRED 20 lines above. That last
     edit DOES move Skip text, so the THREE-WAY contract fired and was discharged: both hooks
     already implement the skip, so the edit aligns prose to shipped behaviour and no hook
     changed, re-proved by hook shasums plus hook-test staying green.

LANGUAGE PASS (2026-09-03): rewrote prose per Anthropic's Fable 5.1 no-mannered-prose
     guidance: direct statement over metaphor and flourish, em dashes replaced with periods,
     semicolons, or commas, and ALL-CAPS emphasis reduced to sentence case outside quoted or
     code text. No trigger, Skip, schema, or hook semantics changed. One rule added: the
     mannered-prose line inside generated <instructions> on WRITING/COMMUNICATION/DOCUMENT
     tasks (see Refine, Rule 10). Both hook files stay byte-identical.

## Design rationale (moved from SKILL.md header, 2026-09-03)

<!-- Design note: the closed 5-element block is a typed input→output contract, a DSPy-style
     "signature" (Khattab et al., arXiv 2310.03714) applied one-shot. This is a single-pass
     human-in-the-loop REWRITER, not an automated optimizer: it deliberately imports NO
     scored-iteration / evolutionary / auto-demo machinery (those need an eval harness). Even
     the 2026 SOTA scored optimizer, GEPA (arXiv 2507.19457, ICLR 2026), still needs numeric
     rollouts against a metric, which this one-shot human-in-the-loop rewriter deliberately
     lacks. The one internal refine loop below is a single bounded critique-then-revise; the
     user is the outer loop. -->

## Versions

- 2026-09-23 (v2026.9.23) — **Opus 5.5 retune, drafting line only.** Anthropic's Opus 5.5 migration guide says Opus 5 prompts carry over well, so no trigger, skip, schema, or matrix rule changed. The drafting techniques gained three clauses grounded in that guide: (1) never ask the executing model to write out its internal reasoning in the answer, because thinking is always on and a request to reproduce it can be declined (`reasoning_extraction`), so ask for the conclusion and its evidence instead; (2) set depth with the effort level, not with "think step by step" or "think less" text, since effort changes thinking more reliably than prompting does; (3) name the specific pattern to avoid rather than a general "avoid a generic look", which the guide reports only swaps one default for another.
- 2026-09-03 (v2026-09-03) — **Language pass, no behavioral change.** Rewrote SKILL.md and the three active reference files (`completion-discipline.md`, `examples.md`, `question-banks.md`) to follow Anthropic's Fable 5.1 no-mannered-prose guidance: metaphor and flourish replaced with the literal phrase (e.g. "breaks ties toward firing" to "resolves ambiguous cases as firing," "pulling weight" to "necessary," "load-bearing" removed from `<critical>`'s protected schema text left untouched, "ceremony" to "unnecessary" or "re-ask," "resurrect a skip" to "override a skip," "rides the closeout" to "is stated in the closeout"); em dashes converted to periods, semicolons, or commas outside code spans, fenced blocks, regexes, quoted hook text, and quoted example prompts; NEVER/ALWAYS/ONLY/MUST/NOT/OR/AND/ALL sentence-cased outside code spans and quoted machine strings; bold removed from whole sentences, kept on the label word opening a rule or table cell; a small number of clearly redundant restated sentences trimmed (e.g. the Phase 0.D matrix-note/paragraph duplication). **Nothing else changed:** the Skip category names and their quoted defining examples, the `<optimized_prompt>` schema and its fenced block, the trigger rules, the channel × score matrix, the handoff selector, "SACRED hard skip" as a term, and both hooks (`prompt-optimizer-nudge.sh`, `prompt-optimizer-stop-check.sh`) are byte-identical to v2026-08-22. **One rule added (P1):** a new Refine bullet, Phase 0.A sentence, Gotchas row, and Rule 10 specify that WRITING, COMMUNICATION, and DOCUMENT tasks carry a single line inside the generated `<instructions>`, "Remove all mannered prose: say what you mean, and use the literal phrase where one exists," sourced from Anthropic's Fable 5.1 prompting guidance; it is one line, added once, exempt from the Economy pass, and never affects firing. `references/versions.md` itself was not rewritten (historical entries preserved verbatim); this entry was prepended per the file's own no-edit-old-entries rule. Same-day structural pass after a two-lens review: header history and design note moved here, Constraints section removed as a duplicate of Rules, three duplicate Gotchas rows removed, the Setup-Recommender gate moved to references/setup-recommender.md with a summary left in place. No trigger, Skip, schema, or hook change.
- 2026-08-29 — Added the lint-enforced `## Feedback loop` contract block to SKILL.md (capture via an internal tracking script); no behavioral change.
- 2026-08-22 (v2026-08-22) — **unlazy completion-discipline merge** (plan: `plans/https-github-com-leonxlnx-unlazy-analyze-tidy-bubble.md`; backup `(internal backup, not published)`). Merged the transferable core of `unlazy` (github.com/Leonxlnx/unlazy, MIT, fetched this session) under a governing constraint the user stated explicitly: the emitted block is ALREADY too long, so the merge had to add near-zero visible output and run in the background. That killed the first carrier design (a new final `<instructions>` step plus two clauses, +3 visible lines per fire). **What landed:** a new `### Completion Contract` section that is a CONTENT gate, evaluated only AFTER the block has already fired — it never fires the skill, never suppresses it, and cannot resurrect a skip-listed prompt. It fires on a two-conjunct test (enumerable set OR derived count, AND silent under-coverage possible) with three exclusions (whole set visible in one short answer; a length cap or a number the user handed you; a specialist owns coverage via handoff). A disjunction was tried first and rejected: it catches every prompt containing a number. When it fires: the final `<instructions>` step IS the countable done-condition, REPLACING the generic verify step rather than adding one (0 lines typical); report-audit and deviation-disclosure are purely behavioural with their evidence riding the closeout sentence CLAUDE.md already requires (0 lines); `<critical>` promotion is a permission, never a mandate. **Output went net-NEGATIVE:** the duplicate `/goal` CTA rendered under the block was removed (the `<suggested_goal>` element carries the pasteable line once), saving 2–4 lines per Document turn — user-authorised, reversing the 2026-08-08 layout-B decision. **Also fixed, user-authorised, in the same change set:** the fire-when-uncertain tiebreaker enumerated the SACRED hard skips but OMITTED the background-task event, which declares itself SACRED 20 lines above — the file contradicted itself and under ambiguity the enumeration would have won. This DOES move Skip text, so the THREE-WAY same-change-set contract fired and was DISCHARGED rather than assumed: both hooks already implement that skip (nudge a0 marker suppression; Stop-hook background-event exclusion in prompt selection), so the edit aligns prose to shipped behaviour and NEITHER HOOK CHANGED — re-proved by pinned hook shasums (`44d25e69…`, `8a373456…`) plus hook-test staying green on its 37 pre-existing assertions. **Rejected from the import:** `GATES.md` artifacts and `gate-check.mjs` (a second unowned enforcement path with no harness is the 2026-08-01 shape); unlazy's Stop hook (a third Stop hook would contend with the two existing ones — issue 55754 is a loop between exactly these); the Depth Tree as a tree (SKILL.md's own design-boundary note rejects planning machinery for a one-shot rewriter; `superpowers:writing-plans` owns it — only the natural-joints heuristic survived, as one Refine bullet); solo/orchestrated mode and the 30-minute subagent threshold (CLAUDE.md owns delegation and is stricter); fresh-context-per-leaf; the `ABANDON: G<n>` syntax (kept the idea, dropped an ID syntax with no ID space); "ignore resource anxiety" (a directive about internal state — kept only its observable consequence). **unlazy provenance, both halves.** Its six-run test reported that baselines already ship zero placeholders (so v1's no-TODO rules are obsolete against current models); that depth arithmetic is fiction (tree 6 cost 1.0–1.5x tree 3, never 8x); and that every SKILL run's report carried 1–3 wrong numbers while BASELINES CARRIED NONE. Read straight, that last finding argues the skill INDUCED the numeric defect through long ledger-keeping runs rather than curing a pre-existing one — so the report-audit rule here is justified from this surface's own record (TITRE batch-3's six silently-unapplied Table-1 overrides; the drain that emailed itself a success; the Gmail probe that returned a confident negative from a probe that never ran), and unlazy's numbers were kept OUT of SKILL.md. Those figures are single-source, n=6, and **UNVERIFIED beyond one fetch** — labelled as such in `references/completion-discipline.md`. **Proof:** hook-test **37/0 pre → 51/0 post** (14 new assertions), and the same 14 run against the frozen pre-merge copy score **43/8 — 8 loud failures**, so the gate cannot pass on the unfixed copy; `lint_agents.py --skill` 0 errors / 0 warnings on both the frozen control and the live copy; region hashes prove the invariants (description `2cfab1e8…`, `### Trigger` `fdae9db5…`, Phase 0 `7f1325a5…` all byte-identical frozen-vs-live; `### Skip` moved by exactly 2 diff lines, the one authorised edit). **UNCHANGED:** the frontmatter description (1021/1024 chars — 3 to spare, so it is mechanically locked anyway); the >1-sentence trigger threshold; skip precedence and the entire Skip list except the one SACRED-list line; the fire-when-uncertain tiebreaker's semantics; the closed schema (no element added, renamed, or dropped — `<suggested_goal>` stays, only its duplicate CTA *rendering* went); the channel x score question matrix; the memory-inference penalty; the bounded multi-dimension refine loop; the no-double-intake handoff protocol and selector; user-override immediacy; and both hook files byte-for-byte. **Follow-up:** the completion rules that live in behaviour rather than in emitted XML have no hook beneath them — the deterministic gate can assert only that the text exists. That trade was directed by the minimal-output constraint; behaviour is covered by a live fault-injection case (a sweep where full coverage is impossible must close with N−1/N and name the miss), not by the harness. **Independent regression (skill-eval, 13 cases = the 9 built-in plus 4 new sweep/count cases that close the built-in set's blind spot):** gate PASS, runner PASS, independent QA scorer PASS, agree=true, 13/13 — both count-word negative controls correctly SKIP and both contract-boundary cases land correctly. The QA scorer also found a REAL defect in the new text and it was fixed before ship: the exclusion clause read "the count is a length cap or a number the user handed you" while the firing condition read "an explicit N" — but an explicit N is ALWAYS user-supplied, so read literally the exclusion nullified its own trigger, and the 13 cases only separated because the worked example anchors "all 47" as canonical. The clause now states the principle outright: an explicit N fires only when it names what must be COVERED, never when it caps what is PRODUCED. Same self-contradiction shape as the SACRED-list bug this change set also fixed — a rule whose two halves disagree resolves to whichever half the reader reaches first.
- 2026-07-12 (v2026-07-12) — **Conversion-enforcement pass** (backup `(internal backup, not published)`). Diagnosis: the hook injected on the measured miss clusters but nudge→invocation conversion stayed low (fire rate well under the 90–95% target) and `/goal` had zero adoptions — under-firing was the only failure mode. **Selection lift (broad):** the nudge `additionalContext` was rewritten TIGHTER (net shorter — UserPromptSubmit context re-injects and accumulates every turn, GitHub issue 40216) into a reasoned classification plus a pre-send checkpoint; a **FIRST-RESPONSE GATE** was added to the Output Rule (a self-review-before-finalizing pass measurably improves instruction-following — Re5, arXiv 2507.05598); a new **High-value fire patterns** subsection names the five miss clusters (attachment-led, pasted-plan/persona, meta/skill-engineering, dense clinical consults, short-but-substantive) with a mandatory precedence carve-out (skip categories still win); a **continuation-new-work carve-out** (a continuation adding new substantive work fires; pure micro-edits still skip); a **fire-on-ambiguity** tiebreaker stated as the user's standing preference with an enumerated SACRED hard-skip list; and the **description** was rebalanced (1021 chars, 0 angle brackets, fire cues front-loaded). **Enforcement backstop (precision, not universal):** a NEW **ARMED Stop hook** (`prompt-optimizer-stop-check.sh`, registered `Stop` in settings.json — contract per `code.claude.com/docs/en/hooks`) blocks turn completion ONLY on the two highest-confidence miss clusters (attachment-led `@`, pasted-plan/persona) and **fails OPEN everywhere else**; it is billed as a precision backstop for those clusters, not the 90–95% guarantee (the broad lift is nudge + description + fire patterns + tiebreaker, per the RD-1 reframe). The loop guard is mandatory-first (`stop_hook_active` → allow; omitting it caused a documented runaway — GitHub issue 55754); plan/bypass/subagent/headless paths all fail open, with a `CLAUDE_PO_STOP_DISABLE=1` opt-out for scheduled/headless runs. The same-change-set contract is now **THREE-WAY** (SKILL.md Skip list + nudge hook + Stop hook). **/goal MAXIMAL:** `<suggested_goal>` is now default-on (every Document/Artifact task including single-pass, plus Chat tasks with an autonomy signal or multi-turn shape), with a pre-filled CTA line rendered under the block; still suggest-only (a `/goal` starts a loop; the evaluator is a small/fast, tool-less model that judges only transcript-surfaced state; ≤4000-char condition with a natural-language turn bound; no `--max-turns` flag). **Setup-recommender** large-project gate relaxed from two signals to **one strong signal**. **Boundary note** refreshed with GEPA (arXiv 2507.19457, ICLR 2026 — even the 2026 SOTA scored optimizer still needs numeric rollouts against a metric, which this one-shot human-in-the-loop rewriter deliberately lacks). **UNCHANGED:** the closed 5-element schema; the channel × score question matrix; the memory-inference penalty; the bounded multi-dimension refine loop; the no-double-intake handoff protocol + selector rows; user-override immediacy; the >1-sentence trigger threshold; and the hook pre-filter regexes (payload-only change). Citations: GEPA arXiv 2507.19457, Re5 arXiv 2507.05598, hooks contract `code.claude.com/docs/en/hooks`, GitHub issues 55754 + 40216 — every arXiv ID and URL verified by a tool call, no fabricated identifiers. **Follow-up:** confirm the live fire-rate on demand (telemetry re-pull) before locking the 90–95% claim.
- 2026-07-03 (v2026-07-03) — **Flagship research-grade pass** (backup `(internal backup, not published)`). Karpathy-style audit + verified external research (Anthropic prompt-eng + Agent-Skills docs; the prompt-optimization literature — DSPy 2310.03714, TextGrad 2406.07496, Bsharat "Principled Instructions" 2312.16171, OPRO/APE/PromptBreeder; Karpathy on context-economy), two adversarial red-team passes, and a `skill-eval` deep gauntlet. **Compression (zero behavior change):** the six repeated Question-Bank tables → one options-only table keyed to the Phase 0.C rubric (77→~18 lines); Rules 1/3/4 → cross-references to their canonical homes; Rule 6 user-override → an explicit (a)/(b)/(c) decision tree. **Enrichment:** a one-line DSPy-signature rationale + an explicit "single-pass, no scored-iteration machinery" design boundary (header note); a compact Bsharat instruction-writing menu in Refine; a `/goal` primer; a matrix note anchoring the score-13+ Document exception; Example 2 shows the pre/post memory-penalty sum; Example 3 shows a lens-filled block; a concrete setup-recommender `Skill()` call. **Contract change (ledgered):** added a Skip category — "block-would-exceed-answer" (the trivial-Chat guard, previously stated only in Output Rule) — mirrored verbatim into the `UserPromptSubmit` hook in the same change set. **CAPS/tone:** softened gratuitous emphasis per current-model guidance (Anthropic: dial back CRITICAL/MUST stacking) while keeping firmness on the three correctness gates (skip-precedence, fire-when-uncertain, closed schema) and the firing hook. **UNCHANGED:** >1-sentence trigger, skip-precedence, closed 5-element schema, channel×score matrix, memory-penalty strictness, bounded refine loop, handoff gates, user-override immediacy. Eval: deep-tier PASS/PASS on an expanded adversarial bank + baseline regression; contract-change ledger in the backup dir.
- 2026-06-26 (v2026-06-26) — **STORM best-practices pass** (backup `(internal backup, not published)`). Studied Stanford OVAL's STORM/Co-STORM and folded its two transferable practices in, additively: (1) **perspective-guided intake** — generalized the existing reviewer-lens question (Example 3) into a named Phase 0.E technique: framing/emphasis questions now offer 2–4 concrete task-relevant perspectives/lenses as options instead of an open "what's the emphasis?", bounded by Economy so it adds no questions; (2) **STORM-shaped → `deep-research` handoff** — new Handoff-selector row + a compact route-when-ALL / don't-route-when-ANY test encoding STORM's good/bad-use judgment (route broad grounded multi-source topic surveys built from scratch; never route the user's own draft/data, single-fact lookups, opinion/taste, specialist-owned tasks, or short answers), with no double-intake (deep-research self-asks 2–3 clarifying questions). Rule 5 + one Gotchas row updated to match. **UNCHANGED:** >1-sentence trigger threshold, skip-precedence, closed 5-element schema, channel × score matrix, memory penalty, the bounded multi-dimension refine loop, and the `UserPromptSubmit` hook (no trigger/skip semantics changed). Eval: ~20 new routing+intake cases + 70-case firing/skip regression via `skill-eval` (medium tier) — see plan Testing/Verification.
- 2026-06-10 — Frontier-model dual-compatibility pass. Added a **Frontier-idiomatic output** note to the Refine section so generated `<role>`/`<instructions>` give-the-reason, lead-with-outcome, avoid redundant enumeration, and never demand reasoning-narration — all model-agnostic, robust on the current and prior frontier Claude models. NO change to the trigger threshold (>1 sentence), skip-precedence, closed 5-element schema, channel×score matrix, handoff selector, or the `UserPromptSubmit` hook. Bumped `lastReviewed`. Eval: firing/skip regression PASSED 9/9 (runner + independent QA).
- 2026-06-07c (v2026-06-07c) — Install-compliance fix for the claude.ai / macOS-app skill validator (description ≤1024 chars and NO XML tags). Rewrote the frontmatter `description` to 1001 chars with no angle-bracket tags (dropped the literal `<optimized_prompt>` reference and the `Source:` line, which carried a stray `>`); all trigger/skip semantics preserved (length-needs-a-task, content-production, cue; skip precedence incl. status checks, deterministic commands, in-prompt continuations). Body, refine loop, and hook unchanged. zip dropped in `~/Downloads/` for desktop-app install.
- 2026-06-07b (v2026-06-07b) — Precision pass from a 70-case adversarial eval (40 real prompts mined from transcripts + 15 sample + 15 edge; 10 runner agents → 5 QA scorers → 1 expert synthesis; expert score 7/10, firing 9/10, precision 6/10; artifacts in `(internal backup, not published)`). Eight surgical fixes (<~250 tokens, no hard constraint touched): (1) **trigger-vs-skip precedence** — skip categories OVERRIDE the length trigger, tiebreaker only after no skip matches; (2) two new skip categories — **status/system-state/verification checks** and **deterministic file/tool commands** with no content to produce (fixes the clearest false-positive: a pure status check that fired a hollow block); (3) **in-prompt continuation detection** keyed on anaphora/edit-verbs (resume/continue/check it/…) instead of unverifiable session state; (4) **closed output schema** — ban invented `<task>/<context>/<constraints>` tags, never drop `<inputs>`/`<instructions>`; (5) **handoff selector** expanded to the CLAUDE.md-mandated gates (biostat-kickoff, stats-plan-reviewer, personalization-gate, clinical-citation-audit/citation-verification); (6) **"capped, not converged"** 4th stop reason — surfaces a genuinely-missing input as an `<inputs>` placeholder + question instead of a thin block; (7) **broadened user overrides** ("just give me", count-overrides-both-ways, just-caps-Q-not-fire); (8) **channel tiebreaker** for the Document/Chat boundary. Plus `<critical>` capped at ≤2 and an Economy-same-pass reinforcement. Deferred (expert): mandatory `<suggested_goal>` obligation. Trigger threshold and the multi-dimension bounded loop unchanged.
- 2026-06-07 (v2026-06-07) — Refine engine + firing + distribution upgrade. **Refine** changed from single-pass / single-weakest-dimension to a **bounded multi-dimension loop**: score all 5 dimensions each pass, fix every dimension < 3 simultaneously, resolve trade-offs toward Alignment, stop on all-3 / convergence / 3 passes; runs on every triggered turn, silent (final block only). Design grounded in multi-dimension-refinement and self-refinement findings (plateau by ~3 passes). **Firing** strengthened to fix under-firing: description rewritten in "Use when…" triggering style with a fire-when-uncertain tiebreaker; skip list narrowed (each category requires "no task / no synthesis"); the `UserPromptSubmit` hook hardened from a hedged nudge to a firm "MUST invoke unless skip-listed." Trigger threshold UNCHANGED at >1 sentence (the 75-word ask was moot — ">1 sentence" already dominates it). **Duplicate resolved:** the stale ≥100-word upstream copy in the Cowork/`anthropic-skills` store is symlinked to this canonical file (matching the existing pattern for citation-verification/fabrication-audit/the grant-review skill/icu-clinical-consult/manuscript-reviewer), so Code + Cowork + `anthropic-skills:` all serve this one file; chat installs the exported `.zip` snapshot. Backups: `(internal backup, not published)`.
- 2026-06-04 — Best-practices review pass (conservative; load-bearing skill). Added `lastReviewed`, Gotchas/Known-Failure-Modes (failure-framed restatement of existing rules), and this Versions log. NO change to: >1-sentence trigger threshold, 5-element XML output, channel×score question matrix, memory penalty, uncertainty override loop, or any handoff gate.
- Pre-2026-06-04 (from frontmatter Source line): user override vs. upstream — measured register; >1-sentence threshold (updated 2026-05-29); 5-element XML output; Document-channel min-Q loosened at score ≥13; Order added as 5th critique dimension; large-project setup-recommender handoff. Memory penalty kept strict per 2026-05-19 audit (Q9).

## Header notes moved from SKILL.md (2026-09-08 cost/intelligence audit)

Verbatim pre-audit SKILL.md header comment (below the title, above "Sharpen the
user's request…"), replaced in the shrink pass with a shorter maintenance note:

<!-- prompt-optimizer v2026-09-03 (LANGUAGE PASS + mannered-prose line; prior v2026-08-22).
     Canonical in public fork.
     Propagation: Code reads canonical natively; Cowork, the .claude-science org store, and
     chat are re-synced snapshots (not live symlinks; verify with shasum after edits).
     MAINTENANCE: the Skip categories below are mirrored in the UserPromptSubmit hook
     hooks/prompt-optimizer-nudge.sh. If a Skip category changes, update the hook's
     additionalContext in the SAME change set. The same-change-set contract is now THREE-WAY:
     this SKILL.md Skip list, the UserPromptSubmit nudge hook prompt-optimizer-nudge.sh, and the
     new Stop hook prompt-optimizer-stop-check.sh must move together whenever the Skip/fire
     semantics change.
     Pre-filter gate (2026-07-09): the hook ALSO pre-filters before printing. It silently
     suppresses injection only on high-confidence trivial prompts (pure greetings, bare acks,
     bare yes/no, tightly-anchored status/verification checks, and single deterministic
     commands), and injects on everything else. This pre-filter is a strict, conservative
     SUBSET of the Skip categories above; it does not implement single-fact lookups, bare
     definitions, in-prompt continuations, or block-would-exceed-answer, which stay enforced
     by this skill in-context, not the hook. If the pre-filter regex changes, keep it a subset
     and update this note. False negatives (failing to inject on a real task) are worse than
     false positives.
     Edit history and design rationale: references/versions.md. -->

Also removed as dated inline comments (no behavioral content, ritual/history only):
- `<!-- >1-sentence threshold (user override 2026-05-29). Fires aggressively on anything past a single sentence. -->` (under `### Trigger`)
- `<!-- Memory penalty kept strict per 2026-05-19 audit (Q9). Do not relax even when the user appears to be continuing prior work; let the user signal continuation explicitly. -->` (under Phase 0.C) — the behavioral content ("kept strict even when the user appears to be continuing prior work") was folded into the Memory inference penalty sentence itself so no rule was lost, only the dated audit citation.

Full attribution for the Refine-section drafting techniques (moved from inline prose
in the 2026-09-08 shrink pass, no rule change): "Frontier-idiomatic output" techniques
(give the reason not only the request, lead with the outcome, enumerate sparingly,
let thinking carry the reasoning, decompose at natural joints, prefer the cheap
reversible action to a prediction) are model-agnostic and hold on every current Claude
model. The "Instruction-writing moves" (name the audience and its expertise, decompose
into ordered steps, state directives affirmatively, assign a role, leave an `<inputs>`
slot for exemplars) are the transferable core of Bsharat et al., "Principled
Instructions," arXiv 2312.16171, applied one-shot rather than as a search.

## Gotchas / Known Failure Modes, moved from SKILL.md (2026-09-08 cost/intelligence audit)

| Thought | Reality |
|---|---|
| "Show the optimized block every turn." | It goes out on every human-typed prompt that is not on the Skip list, follow-ups of 25 words or more included. It does not go out on bare continuations, edits under 25 words, status checks or agent reports. |
| "Both this skill and the grant-review skill/manuscript-reviewer/icu-clinical-consult should run their intake." | No double-intake. The specialist skill runs its intake first; prompt-optimizer then synthesizes one `<optimized_prompt>` from the collected inputs (Handoff protocol). |
| "Audience/Constraints are clear because I remember them from past chats." | Apply the memory inference penalty (3→2, 2→1). Only what's explicit in the current prompt earns full credit; the user may be starting something new. |
| "Score 14, so skip questions." | For Document/Artifact channel even score 13+ asks 1 *content-extending* question (emphasis/framing/reviewer lens), not zero. Only Chat channel goes to 0 Q. |
| "User said 'just do it' but I have one more question." | User override wins immediately. End the intake loop and proceed with assumptions made explicit. |
| "Keep refining until the prompt is perfect." | The refine loop is bounded: fix all weak dimensions each pass, stop at ≤3 passes or on convergence. Gains plateau fast; a 3rd pass is rarely needed. Never show the intermediate passes; only the final block. |
| "Revise only the single weakest dimension." | Old behavior. Fix EVERY dimension scoring below 3 in the same pass; one-at-a-time lets fixing one quietly degrade another. Resolve trade-offs toward Alignment. |
| "It's >1 sentence, so fire." | Length is necessary, not sufficient, and skip categories OVERRIDE it. A multi-clause status check ("what's still running, did it work?"), a deterministic command ("rename X to Y"), or an in-prompt continuation ("resume…", "check it") SKIPS regardless of sentence count. |
| "This continuation is a follow-up, so skip." | Only PURE micro-edits skip ("make the third bullet shorter"). A continuation that introduces NEW substantive work FIRES, "update the files with the following [new scope]…", "resume — and now also draft the discussion" get a fresh block for the new work. |
| "Attachment-led / pasted-plan / one-line ask, looks skippable." | These are the highest-value FIRES. An `@file` attachment is `<inputs>` and the surrounding ask is the task; a pasted plan or persona is context to execute or critique; a short-but-substantive ask still produces content. But skip precedence is unchanged. If a Skip category matches (a bare command, a status check on an attached file, a one-word continuation), it still wins. |
| "The loop stopped, call it converged." | A stop with a dimension still <3 because the input is missing is CAPPED, not converged. Name the missing input as an `<inputs>` placeholder and raise it as a question; don't emit a thin block that hides the gap. |
| "I'm finished, so I'll write the summary." | A report is a set of claims backed by a measurement, never a feeling of completion. Re-measure every derived count at report time or label it unverified, and declare any coverage you did not achieve; a silently narrowed sweep reads exactly like a complete one. |
| "Broad 'write me a report on X', just optimize and answer it inline." | If it needs grounding across many sources discovered from scratch (a survey / landscape / state-of-the-field on a topic), route to `deep-research` and defer intake to it (no double-intake). But do not route the inverse: the user's own draft/data, single-fact lookups, opinion/taste, specialist-owned tasks, or short answers. Those stay inline. See the STORM-shaped route-when / don't-route test. |
| "The block is already long; drop the mannered-prose line to save space." | It is one line, scoped to prose-producing task types, and exempt from the Economy pass. Keep it. |

## 2026-09-08 (cost/intelligence audit) — Shrink pass, no rule change

Ran an internal cost/intelligence audit rubric, itself
sourced from Anthropic's "Optimizing for cost and intelligence" platform docs, the
cost-optimization cookbook, and the "Reducing cost and improving performance" blog).
**Moved to this file:** the versioned header HTML comment (propagation note superseded
by a shorter one in SKILL.md), two dated inline audit-citation comments, the full
attribution/rationale for the Refine-section drafting techniques, and the entire
18-row Gotchas / Known Failure Modes table (a one-line pointer stays in SKILL.md).
**Compressed in place, no meaning change:** the STORM/`deep-research` route-when /
don't-route block, the High-value fire patterns list, the Frontier-idiomatic +
Instruction-writing-moves prose, the Completion Contract's numbered "what it changes"
items, the Goal Handoff condition-writing bullets, and Rule 5 (which had re-enumerated
the full Handoff selector; it now points at Phase 0.A instead of repeating it).
**Unchanged in meaning:** the closed 5-element schema, the FIRST-RESPONSE GATE, every
Trigger and Skip category (all category names, thresholds, and hook-relevant example
phrases preserved), the fire-when-uncertain tiebreaker, the channel × score matrix and
its Document/Artifact 13-15 exception, the memory inference penalty, the bounded
multi-dimension refine loop and its 4 stop conditions, the Completion Contract's fire
test and 3 behavioral effects, the Goal Handoff gate and condition-writing rules, the
Setup-Recommender gate, feedback-loop, and all 10 Rules. Both hooks
(`prompt-optimizer-nudge.sh`, `prompt-optimizer-stop-check.sh`) were read but not
edited; no Skip/fire semantics changed, so the three-way contract was not triggered.
**Word count: 5,865 → 4,277** (27% reduction). The dispatch target was 3,000; that
floor was not reached because this skill's keep-list surface (closed schema,
hook-mirrored Trigger/Skip text, 3 Phase-0 tables, the channel × score matrix, the
refine loop, the Completion Contract, the Goal Handoff, and the Rules list) is
unusually large for this skill relative to others in the same audit pass, and the
rubric instructs stopping above target rather than cutting keep-list content.
