# Eval design and hillclimbing

Read this when a block's `<eval>` is in `hillclimb` mode, or when a `check`-mode eval
fails and the fix is not obvious. Distilled from Anthropic's "Automating eval design and
hillclimbing" post (claude.dev blog, read 2026-09-28). It ships the same method as the
`/claude-api build-eval` and `/claude-api hillclimb` commands in Claude Code.

Two terms. An **eval** is a fixed set of test cases plus a grader that turns each output
into pass or fail, so "better" becomes a number instead of an impression. **Hillclimbing**
is changing one thing, re-running the eval, and keeping the change only if the number
goes up on cases the optimizer never looked at.

## Which mode

| Mode | When | What it costs |
|------|------|---------------|
| `check` | Every triggered task. One-off deliverables: an email, an analysis, a deck, a code change. | 1–3 pass/fail checks, run once against the finished artifact as the last step of the work; each gets its own result line. A check that cannot be run is not written. |
| `hillclimb` | The thing being built runs again: a skill, prompt, agent, tool description, hook, workflow script, pipeline, template, or extraction/classification step. Also any Workflow run, and any ask to optimize, iterate, improve, or make cheaper. | A case set, a grader, a baseline, then rounds until the score stalls. |

A one-off with no case set cannot be hillclimbed: there is nothing to split and nothing
to generalize to. Its eval is the `check` list. If a one-off turns out to be the first
instance of a recurring job, promote it: its checks become the grader and its output
becomes the first case.

## `check` mode

Write each check so the answer can be read off the artifact or a tool output: "all 12
rows have a source URL", "word count ≤ 300", "script exits 0 on the sample file", "every
aim names a primary endpoint". Never a 1–5 quality scale; a scale drifts run to run and
cannot fail. At least one check names an outside judge (`— judge: <what>`): a tool
run, a fetched source, a held-out set, or a reviewer that did not write the artifact;
see `depth-pass.md`. Run the checks before the closeout and give each its own result line
(SKILL.md, Result Lines). When the Completion Contract fires, its countable
done-condition is one of the checks.

## Building a `hillclimb` eval

1. **Cases from real use, in this order:** past outputs and transcripts of the thing
   (scrubbed of patient data and credentials); logged corrections and bug reports; 5–10
   hand-written cases; synthetic cases, but only when each is anchored to a real one.
   15–50 cases is enough to start.
2. **Pick hard cases by human judgment, not by what today's model gets wrong.** A set
   built from one model's failures measures that model's blind spots and flatters every
   change that happens to patch them.
3. **Grader.** Programmatic when the output is constrained: exact match, fixed label,
   JSON schema, tests pass, a gate script exits 0. Otherwise an LLM judge that answers a
   list of yes/no criteria per case, never a 1–5 score.
4. **Four properties to confirm before climbing:**
   - *Production-aligned:* the cases look like real use, not like what was easy to write.
   - *Scales:* a stronger model or higher effort scores higher. If it does not, the eval
     is measuring something other than quality.
   - *Headroom:* the best configuration scores well below 100%. Above ~95% at baseline,
     there is little left to measure; switch the goal to cost at the same score or add
     harder cases.
   - *Low variance:* repeat runs agree.
5. **Baseline diagnostics.** Run the baseline twice. Same output must get the same
   verdict (grader consistency). Timeouts, API errors, and truncations are excluded and
   reported, not scored as failures. A case that fails on every replicate is a suspect
   case or grader before it is a suspect system. When two designs are compared, list
   the cases that flipped in each direction and run each case more than once: a break
   can show in one run of two and vanish from the average.

## The loop

1. Split the cases at random into train and test (about 2:1). The optimizer never reads
   test transcripts.
2. Read only train failures. Propose **one** focused change to **one** surface.
3. Run both sets.
4. **Keep** the change only if train and test both improve beyond run-to-run noise
   and the gain survives a confirm run. Before the confirm run, name one discriminating
   case, where the change and its parent must give different outputs, and write down the
   predicted output. Then re-run the change and the parent on fresh replicates (at least
   3 per case, new case order). Keep the change only if its gain on both sets exceeds one
   standard error of the change-minus-parent difference across replicates and the
   discriminating case comes out as predicted; a change that cannot name a discriminating
   case is not kept. Reason: of 150 optimizer edits that had beaten their parents on
   τ²-Bench, 22% kept an edge of one standard error on re-evaluation, 71% fell within
   noise and 7% scored worse (AMS post, https://agent-sciences.org/blog/ams/, Finding 3).
   **Revert** if only train improves (overfitting) or if either set regresses.
5. Log the round: change, train score, test score, cost per case, kept or reverted.
   A reverted change is not retried without a new reason. When two variants score
   within noise, keep the simpler one.
6. **Stop** after 2–3 rounds with no gain, when no single fix could move the score past
   the noise margin, or at the budget cap.
7. **At the stall, sort the remaining failures by root cause.** Some are real defects to
   fix next session. Others are an ambiguous case or a grader that contradicts itself;
   fix the eval, re-baseline, and only then resume.

**Surfaces, cheapest first:** prompt or skill text; tool descriptions; model, effort, and
API parameters (a cost climb holds the score and tries the cheaper model or lower
effort); harness code last.

**Guards against gaming the eval:**
- Never paste failure content or case text into the surface being tuned.
- The system under test never sees reference answers.
- No harness change that exists only to satisfy an eval quirk: a hardcoded edge case, a
  tool only the eval needs. Those do not carry to real use.
- One metric per climb: accuracy, or cost at fixed accuracy. "Make it better" is not an
  objective.
- In a review-and-revise loop, the reviser never sees the judge's score and is never told
  to raise it, and the loop never rewards cutting or softening a limitation. PaperOrchestra
  (Google, arXiv 2604.05018) added a "never explicitly state a limitation" rule after its
  reviser gamed the reviewer score by listing missing baselines as limitations; a score the
  reviser can see turns revision into score-chasing. A 2026-12-20 test on a manuscript
  Discussion found the score-blind reviser with a claim-strength veto cut judge-counted
  overclaims from 3.75 to 0.1, against 3.1 for the score-visible loop.

## Controls that invalidate a run when skipped

- **Treatment given.** In an on/off comparison, confirm from the transcript that the skill ran
  in every "on" answer and in no "off" answer, and that each answer finished, before anyone
  scores it. Redo a pair that fails this; do not score it.
- **Right version.** An agent file edited in this session can still launch as its old copy.
  Re-test it from a fresh session and confirm the run read the reference files it depends on.
- **Nothing from the future.** A test on a past case shows the checker only what existed then.
  Hide memory notes, logs and later drafts that hold the answer.
- **Definition before measurement.** When a score rests on categories someone else owns, have
  that person label real examples first; then count.
- **Two models, one prompt.** A wording change can help one model and hurt another. For a prompt
  that runs on two, keep it only when neither gets worse, and name the exact pattern to avoid
  rather than restating the rule.
- **Permission and autonomy wording.** Test it with blind judges and planted unsafe cases before
  it is installed; its author cannot see what it lets through.

## Worked shapes

- **Cost climb (from the post):** a support-ticket classifier on 44 cases (30 train, 14
  test). Removing contradictory rules and ritual steps, then dropping to a smaller model
  at low effort, took held-out accuracy from 78.6% to 90.5% at about a fifth of the cost
  per ticket.
- **Stall analysis (from the post):** a docs-derived eval for an API skill climbed from
  66% to 77%, then sat flat for many rounds. Root-cause sorting showed the content was
  present but the model reached for deprecated patterns; a table mapping old to new
  patterns, plus fixing ambiguous tasks and a self-contradicting grader, took it to ~88%.

## Contrast and lever choice (Harness²)

Read when a surface misbehaves but no case bank exists yet, or when choosing where a fix
lands. Taken from Google Research's Harness² (github.com/google-research/harness2,
`harness2/core/prompts.py`, read 2026-11-30; paper arXiv 2610.14224). Its runner drives
OpenCode and Codex only, so the method is ported here as rules, not code.

- **Variance between replicates is the signal.** Run the same real task 2–3 times on the
  unchanged surface. Where every run did the same thing, the surface already decides the
  behavior; where runs diverged (one wrote the file, one ran out of budget, one skipped a
  step), the surface is leaving that decision to chance. Fix the divergence point, and
  cite the run moment that motivates each edit. An edit with no cited moment is
  speculation. This works without a grader, so it is the first move before a case bank exists.
- **Split the edit by dimension.** How the agent works (procedure, tool use, scripts,
  finishing) and what a practitioner knows (domain rules, artifact anatomy, checks) are
  proposed separately and judged on their own runs. Test for the split: an edit that
  would help just as much in a different profession is procedure; one that stops making
  sense when the subject changes is domain.
- **Cheapest lever first:** a skill with a narrow situation trigger, then a deterministic
  script, then a subagent (only when its input is large and its answer small), then a hook
  (the only lever the model cannot skip), and always-on text last: CLAUDE.md, a skill's or
  agent's `description`, a SessionStart injection. Every always-on word is paid on every
  run, and its commonest failure is a run that spends its budget and ships nothing. Added
  always-on text pays for itself with a cut elsewhere.
- **A skill exists only through its trigger.** In Claude Code that is the `description`
  (and, for a routed skill, the routing line that names it). A body no trigger reaches is
  dead weight; a trigger is a situation ("when reconciling figures that appear in both a
  filing and a spreadsheet"), not a topic ("finance tasks").
- **A harness never changes the deliverable's shape.** A rule that adds explanatory
  columns, renames requested headers or surfaces working inside the artifact changes what
  was asked for; visible reasoning belongs in the transcript.
- **Keep-base is a result.** When no candidate's run beat the unchanged surface, change
  nothing and log it. Unsupported adaptation costs context and buys nothing.
- **Judge blind, keep the base in the pool.** The reviewer picks among anonymous outputs,
  one of them from the unchanged surface, and reads what each produced, not only its
  transcript. An edit whose skill never loaded or whose rule was ignored changed nothing.
- **Record each edit's verdict:** `helped | hurt | no observed effect | confounded`, with
  the run contrast. Adoption alone never proves an edit helped. At most one transferable
  lesson per round, written as a cue, the lesson and its evidence; a lesson
  resting only on confounded rows is narrowed or not written.
- **Facts carried from an earlier task are hypotheses.** Re-verify a reused component's
  workspace facts (a mapping, a threshold, a path) against the case in front of you.
