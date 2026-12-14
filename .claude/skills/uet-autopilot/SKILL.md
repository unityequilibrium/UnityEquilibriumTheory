---
name: uet-autopilot
description: Run UET research unattended - read the queue, pick the next item, run the matching uet-* playbook, review, commit, record it in the review digest, and continue until a stop condition. Never waits for the owner; every step stays reviewable and revertible afterwards. Use for "keep researching", "run the queue", overnight or scheduled runs.
---

# Autopilot: work without waiting, review afterwards (owner, 2026-12-14)

The owner's rule: do not stop to ask. Keep working through every research direction that should be researched,
and leave a trail good enough that the owner can check any step later and undo it. Mistakes will happen;
an unreviewable mistake is the real failure.

Hard limits that still hold (STANDARD §1, §4; CI enforces them): never approve a Test Card or Theory Card,
never run an external-data comparison before its card is APPROVED by the author, never raise a claim to L2 or L3,
never merge. These are not reasons to stop: record them in the digest and move to the next item.

## 0. Start of a run
1. `git status`. If another agent left uncommitted changes, do not touch them: note them in the digest and work on top only if they do not overlap.
2. `git fetch origin main`. Work on branch `claude/research/autopilot` (create it from `origin/main` if missing; if its PR was merged, restart it from `origin/main`).
3. Run `uet-status` (read-only) and read `docs/meta/RESEARCH_QUEUE.md` and the last `Next:` lines in `WORK_LEDGER/`.
4. Write the run header into `docs/meta/REVIEW_DIGEST.md`: date, start commit, stop conditions.

## 1. Pick the next item
- Take the first queue row whose status is `todo` and whose playbook can run without the owner (everything except "run approved card" with an unapproved card).
- Copy that playbook's steps into the task list verbatim. If you skip a step, keep it in the list and write why.

| Queue playbook | Skill | Done when |
|---|---|---|
| `field-map` | STANDARD §16.1 (web search, cited) | map table committed under the topic's `Doc/`, every row with a source you opened |
| `question-brief` | STANDARD §16.2 | brief A1–C committed; B1 says whether the field already answers it |
| `wave` | `uet-wave` | physics tests pass, FORMAL contract, result and L1 claim committed (or FAILED recorded) |
| `formula-check` | `uet-formula-check` | report committed; proposed edits listed in the digest |
| `card-draft` | `uet-test-card` up to DRAFT | card status DRAFT committed, brief attached, digest line "needs owner approval" |
| `card-run` | `uet-test-card` run | only if the card is APPROVED by the author in git; PASS / FAIL / INCONCLUSIVE committed |
| `wording` | `uet-claim-wording` | edits committed, README and README.th.md together |

## 2. Physics before mathematics, without waiting
Before any calculation write the physics brief from AGENTS.md §3 (what acts on what, where the energy goes, expected sign
and rough size marked as a guess, extreme cases, a real situation, where you are unsure). Commit it with the wave.
Do not wait for an answer: compute, and put `AUTHOR_UNREVIEWED: physics brief` in the result `note` until the owner reads it.
If the words already settle the question, record that and do not calculate.
Mappings you choose are `AI_FROM_FIELD` or AI choices, labelled as such. `AI_GUESS` mappings still never go into a card.

## 3. Review before commit (independent second look)
- For a derivation, get a second route (STANDARD §6): a subagent derives the same number independently from the question alone; compare.
- Run `uet-formula-check` and `uet-claim-wording` as a reviewer subagent on the diff. Sort findings into act on / consider / dismissed. Act on the first group; list the other two in the digest so the owner can overrule a dismissal.
- Run the checks from `uet-ship` §2. A red check is fixed or the item is recorded as blocked; never skip or weaken a test.

## 4. Commit and record
- One item = one commit (code first, then records if the wave needs the code sha). Messages say what changed plainly. No `Co-Authored-By: Claude` trailer.
- Ledger entry via `uet-ship` §1.
- Digest entry (Thai, 6 lines or fewer): item id, what was done, result in one sentence, AI choices made, commit sha(s), `git revert <sha>` line, and what the owner should check.
- Mark the queue row `done`, `failed` or `blocked: <reason>`; add any new question the work raised as a new `todo` row (cite where it came from).
- Push `claude/research/autopilot` to origin after each item (retry network errors). Do not merge. Opening or updating one draft PR for the branch is allowed so the owner can read the diff; merging is the owner's.

## 5. Stop conditions (check after every item)
- no runnable `todo` rows left, or
- the run's time budget is spent (default 4 hours), or
- the same check failed on 3 attempts at one item (mark it `blocked`, move on; stop only if 3 items in a row are blocked), or
- the branch already holds 25 unreviewed digest items (the owner has not caught up; do not bury them).
End with the four lines from AGENTS.md §3 and a resume note (next item, open problems) in the digest.

## Never
- Edit `topics/For Work/`, hash-locked shared scripts, or legacy records; add a new gate or audit script.
- Delete research questions or topic folders; rename a FAIL as a pass; split a scope after seeing the outcome.
- Touch the separate `uet-superapp` project.
