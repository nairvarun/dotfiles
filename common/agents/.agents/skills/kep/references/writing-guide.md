# How real KEPs are written

## Rules that matter most

Read this section first; read the rest only for the section you are writing.

1. Summary = release note for users, 1-2 paragraphs, no implementation detail.
2. Motivation = evidence (incidents, tickets, metrics, current workaround and its cost), one subsection per problem.
3. Non-Goals fence scope and say why each is out.
4. Proposal = the user-facing contract and defaults; Design Details = the how, with real types, YAML, logic, failure handling.
5. Risks = adversarial: misuse scenarios, blast radius, this component being down.
6. Every PRR question answered concretely: real metric names, real flags, numbered manual test steps. "No" is an answer; blank is not.
7. Every alternative gets its own subsection with why it was rejected; nothing rejected is ever deleted.
8. Every factual claim matches the code; unknowns are `[guess]` or UNRESOLVED, never stated as fact.


Distilled from the official template and these merged KEPs in kubernetes/enhancements
(`keps/<sig>/<dir>/README.md` on `master`):

| KEP | Size | Worth studying for |
|---|---|---|
| sig-apps/3017-pod-healthy-policy-for-pdb | ~500 lines | A small, complete KEP: one new field, every PRR answer short and concrete, abandoned design kept |
| sig-apps/961-maxunavailable-for-statefulset | ~1,000 | Rollout-behaviour change to an existing controller |
| sig-scheduling/3521-pod-scheduling-readiness | ~1,200 | Gating an existing flow; user stories |
| sig-node/2400-node-swap | ~1,400 | Many graduation stages (alpha, alpha2, beta1-3, GA); best practices; long dated history |
| sig-node/1287-in-place-update-pod-resources | ~1,900 | State machines, flow control, failure handling, metric-by-metric instrumentation, exhaustive named test cases |
| sig-node/753-sidecar-containers | ~2,000 | Motivation by concrete problem; naming debate; abuse scenarios as risks; 5 numbered alternatives |
| sig-api-machinery/3488-cel-admission-control | ~3,400 | Background + design Considerations before Proposal; phased delivery; many use cases; alternatives grouped by decision |

Fetch any of them when you need a model for a specific section:
`curl -sL https://raw.githubusercontent.com/kubernetes/enhancements/master/keps/<sig>/<dir>/README.md`.

## The template is a floor, not a ceiling

All of them keep the template's top-level skeleton in order (Summary, Motivation, Proposal,
Design Details, Test Plan, Graduation, Upgrade/Downgrade, Version Skew, PRR, Implementation
History, Drawbacks, Alternatives) so a reader always knows where to look. They then **add
subsections freely inside** that skeleton, and add a few extra top-level sections where needed:

- `## Background`: prior art, earlier prototypes, related KEPs (3488).
- `## Considerations`: design principles that constrain the solution, argued before the
  proposal (3488: webhook parity, configurability, migration, compliance).
- `### Naming`: a separate subsection when names are contentious (753).
- `### Phase 1` / `### Phase 2` inside Proposal when delivery is staged (3488).
- `## Future Work` or `### Future Enhancements`: what is consciously deferred (3017, 1287, 3488).
- `## Abandoned Alternative Implementation`: designs that were built or merged into the KEP
  and later dropped, with why (3017).
- `### Affected Components`, `### Instrumentation` (one subsection per metric) (1287).

## Section by section

**Summary.** One or two paragraphs a non-expert can read as a release note. It says *what
changes for users*, not how it is built. The sidecar KEP needs four lines; the PDB KEP names
the new field and the choice it gives. No implementation detail, no history.

**Motivation.** The strongest KEPs argue from evidence: links to issues, bug reports,
incident write-ups and prior discussions; "some companies are already running a fork with
this" (753). Split into one subsection per concrete problem (753: "Problems: jobs with
sidecar containers", "Problems: service mesh", ...). Name the current workaround and why it
hurts. Locally: cite incidents, Grafana panels, PromQL/LogQL results, Slack threads, tickets.

**Goals / Non-Goals.** Short bullets. Goals are outcomes that can be checked, not tasks.
Non-goals explicitly fence scope and often say *why* they are out ("Not because this isn't
important, but it is unclear if PDB is the right tool for this", 3017). Reviewers use
non-goals to cut scope creep; write them carefully.

**Proposal.** The *what*, at the level of the user-facing contract: API shape, new fields,
behaviour, defaults. State the default explicitly and whether existing behaviour changes when
nobody opts in. Big KEPs put user stories here, each a concrete persona and scenario (3488
has more than ten "Use Case:" subsections; 2400 has stories like "Long-running applications
that swap out startup memory").

**Risks and Mitigations.** Think adversarially. 753 lists seven numbered "Scenario N" cases
of users *misusing* the feature (balloon sidecars, sidecars that never become ready, keeping
a sidecar alive to burn CPU on termination) and judges each. Also cover security, UX, and
impact on other teams and tooling.

**Design Details.** The *how*, as concretely as possible: Go types with their doc comments,
YAML examples of the objects, state tables, sequence or flow descriptions, ordering
guarantees, behaviour on restart and on partial failure (1287: "Kubelet Restart Tolerance",
"Container resource limit update failure handling"). Interactions with neighbouring features
get their own subsections (1287: Swap, Sidecars, QoS Class, Resource Quota). For a
controller or webhook: what it watches, how it reconciles, idempotency, leader election,
what it does when the API server or its dependency is down, how it fails (open vs closed).

**Test Plan.** Name the tests. Mature KEPs list unit tests per package with coverage,
integration tests, and e2e scenarios as headed cases ("Kubelet restart test cases", "API
server is down: failure to update containers status"), plus upgrade/downgrade and resource
usage tests. Locally, include the env where each test runs (preview namespace, staging, a
canary in pilot) and how it is verified.

**Graduation Criteria.** Concrete, checkable gates per stage: "N weeks in staging without X",
"metric Y below Z", "documented runbook", "all UNRESOLVED closed". 2400 shows that adding
intermediate stages (alpha2, beta1-3) is normal when the change is risky.

**Upgrade / Downgrade and Version Skew.** Describe the mixed state explicitly: what happens
to objects written by the new version when you roll back; old and new components running at
once. 753 has separate "Upgrade strategy" and "Downgrade strategy" subsections.

**PRR questionnaire.** Answer *every* question, briefly and specifically. KEP-3017 is the
model: real metric names (`apiserver_request_total{resource="pods",subresource="eviction"}`),
"No, the eviction API already fetches the PDB", estimated object size increase ("about 15B"),
and a numbered manual upgrade → downgrade → upgrade test procedure. "No" and "N/A" are
acceptable answers; blank is not.

**Implementation History.** Dated bullets, newest last, each linking the PR or discussion:
`- 2026-12-08: KEP drafted (provisional).` 2400 traces back to the first issue in 2015.

**Drawbacks.** An honest case against doing it (2400: "swap is less predictable... could
hide a problem of a container reaching its memory limits"). If the only drawback is "it
costs effort", say what else that effort would buy.

**Alternatives.** Each alternative gets its own subsection with what it is and *why it was
rejected*. 753 numbers them ("Alternative 1. Sidecar containers as a separate collection").
3488 groups them by decision point ("Type checking alternatives", "CEL variables
alternatives"). Include "do nothing / keep the workaround" when it is a real option.

## Style

- Neutral, technical, first-person plural ("we propose"). No marketing.
- Link everything: code at a pinned commit, issues, PRs, dashboards, other KEPs.
- Concrete over abstract: real field names, real metric names, real numbers.
- Wrap lines; keep PR-sized edits focused on one topic.
- Disagreement stays visible in `<<[UNRESOLVED]>>` blocks until resolved, then the decision
  and its reason replace the block.
- A KEP is a living document: "Merge early and iterate" (template). A short, honest
  provisional KEP beats a long speculative one.
