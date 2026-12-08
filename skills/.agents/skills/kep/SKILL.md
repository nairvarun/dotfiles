---
name: kep
description: "Write the plan for a change as a KEP (Kubernetes Enhancement Proposal format) before implementing it, keep it updated while implementing, and export KEPs to .docx or .pdf. Use when the user types /kep, asks for a KEP, design doc, proposal or plan for a non-trivial feature, controller, webhook, infra or platform change, says 'plan this before we build it' or 'write up what we built', records a decision or approval on an existing KEP, or asks to export, convert, print or share KEPs as Word/docx/PDF. Also use to list the KEPs of the current project or report their status (which are provisional, what blocks them), and while implementing an approved KEP so the KEP stays in sync with the code."
user-invocable: true
---

# KEP: plan in Kubernetes Enhancement Proposal format

Varun wants plans written as KEPs **before** implementation starts. A KEP is the single source
of truth for a change: why it exists, what it changes, how it is rolled out and rolled back, and
what was rejected. It stays alive: it is updated whenever a decision is made or the code shows
something new.

Files in this skill (paths relative to `~/.claude/skills/kep/`):

| File | When to read |
|---|---|
| `references/writing-guide.md` | Creating a KEP: read the "Rules that matter most" section first; the rest only for the section you are writing. |
| `assets/README.md`, `assets/kep.yaml` | Skeletons to copy for a new KEP. |
| `references/upstream/README.md` | Official template, verbatim. Its HTML comments are the authoritative guidance per section; consult when unsure what a section wants. |
| `references/upstream/kep.yaml` | Official metadata template. |
| `scripts/kep_export.py` | Export (run it; no need to read it). |


## Pick the mode

- **Create**: a new problem or task (also a follow-up an earlier KEP listed as a non-goal: that is a new KEP that links back).
- **Write up existing work**: code already exists but the plan was never written: Create, plus the "After the fact" notes.
- **Update**: a decision, approval, design change or progress on an existing KEP: edit it in place (checklist below). One KEP covers one change for its whole life; the next rollout stage is an update, not a new KEP.
- **List**: show number, title, status, last-updated for every `keps/*/kep.yaml`.
- **Export**: the user asks for a docx or pdf.

## Where KEPs live

1. Project root: `git rev-parse --show-toplevel` (in a worktree this is the worktree, which is right: the KEP travels on the branch with the code).
2. Reuse an existing KEP directory: `keps/`, `docs/keps/`, `docs/enhancements/`, `enhancements/`
   (`find . -maxdepth 3 -type d \( -name keps -o -name enhancements \) -not -path '*/node_modules/*'`).
   Otherwise create `keps/` at the repo root. A repo holding several projects (e.g. two controllers)
   still has one `keps/` at the root; `components` in `kep.yaml` says which project a KEP covers.
3. Each KEP is `keps/<N>-<short-kebab-title>/` with `README.md` and `kep.yaml`. `N` is the next free
   integer, **no zero padding** (`1-`, `2-`, not `0001-`): `ls keps | grep -oE '^[0-9]+' | sort -n | tail -1`, plus 1.
4. Not in a git repo, or the work spans several repos: ask where it should live (suggest the repo that carries most of the change).

Do not commit or push unless asked. Always give the path.

## Ground every claim in the code

Before writing or updating a KEP, read the code it describes (entry point and flags, reconcile or
handler logic, RBAC, manifests, tests) and **cross-check every factual claim**, both in what you
write and in existing KEPs you link to or edit: names, defaults, flags, failure policies, replica
and resource settings, what is and is not tested.

When a KEP and the code disagree:
- In the KEP you are writing, describe what the code does, and note the gap if the KEP intends something different.
- In a KEP you were not asked to edit: do not edit it; list the mismatches in your reply (file:line on both sides) and offer to fix.
- When a new decision makes existing code wrong (e.g. fail-open decided, code still fails closed): record it as the first item of the build plan; change the code only if asked.

Live state (clusters, Grafana) is read-only: always `--context`, never mutate. If you cannot verify
something, mark it `[guess]` or put it in an UNRESOLVED block; never state it as fact.

## Creating a KEP

1. Research as above; collect links, metric names, numbers and file paths you will cite.
2. Copy `assets/README.md` and `assets/kep.yaml` into the new directory. Fill `kep.yaml`: status
   `provisional`, creation-date and last-updated today, authors as `@<github-handle>` (from existing
   KEPs, `gh api user -q .login`, or the git user name if neither is available).
3. Write in this order: Summary, Motivation (Goals, Non-Goals), Proposal, Design Details, Risks,
   Test Plan, Graduation, PRR questionnaire, Drawbacks, Alternatives, Implementation History. If the
   *problem* is unclear for new work, stop and ask before writing the design.
4. Depth follows blast radius: ~500 lines for a small change (upstream KEP-3017), thousands for a
   new API. Anything that can block deploys, evictions or scaling in prod gets the full PRR section.
   Sections marked `(Optional)` may go; mandatory ones are never deleted (write `N/A: <reason>`).
   **Every PRR question in the skeleton gets an answer**, even "No".
5. Open questions use the upstream marker, each with options and a recommendation:
   ```
   <<[UNRESOLVED short topic / who decides / blocks: beta ]>>
   The question, the options, and the recommendation.
   <<[/UNRESOLVED]>>
   ```
6. Remove all template guidance comments; keep `<!-- toc -->` markers and regenerate the ToC.
7. Wrap prose at ~100 columns (headings, tables, code and URLs are exempt).
8. Hand over: path, 3-5 line summary, the UNRESOLVED list, and any code mismatches found. Do not
   implement while the KEP is `provisional` unless told to.

### After the fact (writing up existing work)

- Status is still `provisional`: approval is what makes a KEP `implementable`, not the code existing.
- Treat notes files (`OPEN_POINTS.md`, TODOs, READMEs) as inputs: their blockers become risks,
  graduation gates or UNRESOLVED items. Check their claims against git too (they go stale).
- Record the commit the KEP describes in `kep.yaml` (`code-ref`; for a new feature on existing code,
  the commit it builds on), and date Implementation History
  entries from git history where possible (`git log --follow --format='%ad %s' --date=short -- <dir>`).
- Do not stop to ask about the problem framing; infer it from the code and notes, and mark the inference.

## Updating a KEP (checklist)

Edit in place. For each item, do it or confirm it does not apply:

1. **Status and metadata**: `status`, `last-updated` (today), `approvers` / `reviewers` when someone approved,
   `stage` and `rollout` dates when promoting, `switches` / `metrics` if they changed.
2. **Each settled UNRESOLVED block** becomes the decision: state it, who decided and when, and *why*
   (if the user gave no reason, write the best reason you can and say so). Rejected options move to
   Alternatives with their reason; never delete them.
3. **Ripple the decision** through every section it touches: Proposal, Design Details, Risks, Test Plan,
   Graduation, PRR (enablement, rollback, monitoring, failure modes), Drawbacks.
4. **Fill gaps**: moving to `implementable` requires Design Details, Test Plan, Graduation Criteria and
   every PRR question answered; `assets/README.md` has the full PRR question list. Fill thin sections
   rather than leaving them. Work the decision creates (code changes, config, alerts) goes in a
   `### Build plan` subsection at the end of Design Details, ordered, with file paths.
5. **Check the code** against the new decision (see "Ground every claim").
6. **Implementation History**: add a dated line (`- 2026-12-08: Approved by @x; implementable. Decided: ...`).
7. Regenerate the ToC if headings changed.

## Status lifecycle

`provisional` (drafted) → `implementable` (approved; build may start) → `implemented` (in the final
environment). Also `deferred`, `rejected`, `withdrawn`, `replaced` (set `replaces` / `superseded-by`).

UNRESOLVED blocks are allowed after `implementable` only if they do not block the current stage;
each must say which stage it blocks (`blocks: beta`). Everything blocking the next promotion must be
resolved before that promotion. When code diverges from the KEP during implementation, update the
KEP in the same change and record why; dropped designs go to Alternatives.

## Adapting upstream concepts to this environment

Keep the template's section names so the documents stay recognizably KEPs, but interpret them:

| Upstream | Here |
|---|---|
| SIG / owning-sig | Owning team or charter (`sre`, `rpe`, `infra`); participating teams likewise |
| Enhancement issue | Local number; link Jira / GitHub issue in `tracking` if one exists |
| Milestones `v1.30` | Environments and dates. **App chain** `preview → stable → staging → pilot → prod` for anything that runs on, or changes, app workloads on the workload clusters (controllers and webhooks acting on app pods included). **Infra chain** `seed → platform-preprod → platform-pilot → platform-prod` for platform tooling running on the platform clusters (Argo CD, Argo Workflows, ...). A cluster-wide component installed once per cluster is promoted by cluster (`preview` cluster, `preprod` cluster, `prod` cluster); say so |
| alpha / beta / GA | alpha = first env, opt-in or dry-run; beta = pre-prod and pilot; stable = prod everywhere. Graduation criteria = evidence needed to promote |
| Feature gate | The switch: Helm value, Argo CD Application, flag, env var, webhook `failurePolicy` / `namespaceSelector`, policy mode, label opt-in. Name the file in Git |
| Version skew | Mixed states during rollout: canary vs stable pods, old vs new replicas, objects created before the change |
| Upgrade / downgrade | Roll forward / back via Git revert + Argo sync; what happens to objects the new version wrote |
| PRR "API server down" | Also: what happens when *this* component is down (fail open / closed) and whether it can block deploys, drains or scaling |
| SLIs / metrics | Real metric names, plus the Grafana datasource / dashboard where they are visible |

For projects outside Supermoney infra, use that project's own environments and owners.

## Export to .docx / .pdf

Only when asked. Needs `uv` (pandoc comes via `pypandoc_binary`) and, for PDF, Chrome / Chromium /
Edge / Brave. One run can produce everything:

```bash
S=~/.claude/skills/kep/scripts/kep_export.py
uv run "$S" keps --pdf combined --docx each --title "Controller KEPs design review" --out ../exports
uv run "$S" keps/2-qos-validating-webhook --pdf each          # one KEP
uv run "$S" keps --docx each --out ~/Desktop
```

- Inputs: KEP directories, `README.md` files, or a directory of KEPs.
- `--pdf` / `--docx` take `each`, `combined` or `both`. A combined document gets a cover page that
  indexes every KEP (status, owner, last updated, open questions) and lists the open questions.
- Output names: `<kep-dir>.<ext>` per KEP; `<title-slug>-<date>.<ext>` combined. Title: what the user
  called it, else "<repo> KEPs".
- Default output dir `~/Downloads/kep-exports/` (kept out of the repo). Report the absolute paths printed.
- Exports render the KEP as it is. In your reply, point out KEPs still `provisional` and their open
  questions, since reviewers will ask.
