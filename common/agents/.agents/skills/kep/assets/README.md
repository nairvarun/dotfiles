# KEP-N: Short, descriptive title

<!-- Short hints below are for the author; delete every comment block when the draft is done.
Full guidance for each section: ~/.claude/skills/kep/references/upstream/README.md -->

<!-- toc -->
- [Summary](#summary)
- [Motivation](#motivation)
  - [Goals](#goals)
  - [Non-Goals](#non-goals)
- [Proposal](#proposal)
  - [User Stories (Optional)](#user-stories-optional)
  - [Notes/Constraints/Caveats (Optional)](#notesconstraintscaveats-optional)
  - [Risks and Mitigations](#risks-and-mitigations)
- [Design Details](#design-details)
  - [Test Plan](#test-plan)
  - [Graduation Criteria](#graduation-criteria)
  - [Upgrade / Downgrade Strategy](#upgrade--downgrade-strategy)
  - [Version Skew Strategy](#version-skew-strategy)
- [Production Readiness Review Questionnaire](#production-readiness-review-questionnaire)
  - [Feature Enablement and Rollback](#feature-enablement-and-rollback)
  - [Rollout, Upgrade and Rollback Planning](#rollout-upgrade-and-rollback-planning)
  - [Monitoring Requirements](#monitoring-requirements)
  - [Dependencies](#dependencies)
  - [Scalability](#scalability)
  - [Troubleshooting](#troubleshooting)
- [Implementation History](#implementation-history)
- [Drawbacks](#drawbacks)
- [Alternatives](#alternatives)
- [Infrastructure Needed (Optional)](#infrastructure-needed-optional)
<!-- /toc -->

## Release Signoff Checklist

- [ ] KEP approved by the owner (status `implementable` in `kep.yaml`)
- [ ] Design details are complete; no `UNRESOLVED` block blocks the current stage (each says `blocks: <stage>`)
- [ ] Test plan is in place and tests exist for each environment
- [ ] Graduation criteria for every environment are defined
- [ ] Production readiness questionnaire answered
- [ ] Runbook / user-facing docs written and linked
- [ ] Dashboards and alerts exist for the SLIs below

## Summary

<!-- 1-2 paragraphs, release-note quality: what changes for users. No implementation detail. -->

## Motivation

<!-- Why now. Evidence: incidents, tickets, metrics, dashboards, current workarounds and their cost.
One subsection per concrete problem if there are several. -->

### Goals

<!-- Checkable outcomes. -->

### Non-Goals

<!-- What is explicitly out of scope, and why. -->

## Proposal

<!-- The "what": user-facing contract, defaults, whether behaviour changes for those who do not opt in. -->

### User Stories (Optional)

#### Story 1

### Notes/Constraints/Caveats (Optional)

### Risks and Mitigations

<!-- Think broadly: misuse scenarios, security, blast radius, other teams, failure of this component. -->

## Design Details

<!-- The "how": types/CRDs, YAML examples, reconcile logic, ordering, failure handling, restarts,
interactions with neighbouring systems. Link code at a pinned commit. -->

### Test Plan

[ ] I/we understand the owners of the involved components may require updates to existing tests
to make this code solid enough prior to committing the changes necessary to implement this
enhancement.

##### Prerequisite testing updates

##### Unit tests

<!-- - `<package>`: `<date>` - `<coverage>` -->

##### Integration tests

##### e2e tests

<!-- Named scenarios, and the environment each runs in (preview / staging / pilot canary). -->

### Graduation Criteria

<!-- Evidence needed to promote to each environment in the chain. -->

#### Alpha

#### Beta

#### GA

#### Deprecation (Optional)

### Upgrade / Downgrade Strategy

<!-- Rolling forward and back (Git revert + Argo sync). What happens to objects the new version wrote? -->

### Version Skew Strategy

<!-- Mixed states during rollout: canary vs stable, old/new replicas, pre-existing objects. -->

## Production Readiness Review Questionnaire

### Feature Enablement and Rollback

###### How can this feature be enabled / disabled in a live cluster?

- [ ] Switch (Helm value / Argo Application / env var / policy mode / label opt-in)
  - Where it lives in Git:
  - Components depending on it:
- [ ] Other
  - Describe the mechanism:
  - Will enabling / disabling require downtime of the control plane?
  - Will enabling / disabling require downtime or reprovisioning of a node?

###### Does enabling the feature change any default behavior?

###### Can the feature be disabled once it has been enabled (i.e. can we roll back the enablement)?

###### What happens if we reenable the feature if it was previously rolled back?

###### Are there any tests for feature enablement/disablement?

### Rollout, Upgrade and Rollback Planning

###### How can a rollout or rollback fail? Can it impact already running workloads?

###### What specific metrics should inform a rollback?

###### Were upgrade and rollback tested? Was the upgrade->downgrade->upgrade path tested?

###### Is the rollout accompanied by any deprecations and/or removals of features, APIs, fields of API types, flags, etc.?

### Monitoring Requirements

###### How can an operator determine if the feature is in use by workloads?

###### How can someone using this feature know that it is working for their instance?

- [ ] Events
  - Event Reason:
- [ ] API .status
  - Condition name:
  - Other field:
- [ ] Other (treat as last resort)
  - Details:

###### What are the reasonable SLOs (Service Level Objectives) for the enhancement?

###### What are the SLIs (Service Level Indicators) an operator can use to determine the health of the service?

- [ ] Metrics
  - Metric name:
  - [Optional] Aggregation method:
  - Components exposing the metric:
  - Grafana datasource / dashboard:
- [ ] Other (treat as last resort)
  - Details:

###### Are there any missing metrics that would be useful to have to improve observability of this feature?

### Dependencies

###### Does this feature depend on any specific services running in the cluster?

### Scalability

###### Will enabling / using this feature result in any new API calls?

###### Will enabling / using this feature result in introducing new API types?

###### Will enabling / using this feature result in any new calls to the cloud provider?

###### Will enabling / using this feature result in increasing size or count of the existing API objects?

###### Will enabling / using this feature result in increasing time taken by any operations covered by existing SLIs/SLOs?

###### Will enabling / using this feature result in non-negligible increase of resource usage (CPU, RAM, disk, IO, ...) in any components?

###### Can enabling / using this feature result in resource exhaustion of some node resources (PIDs, sockets, inodes, etc.)?

### Troubleshooting

###### How does this feature react if the API server and/or etcd is unavailable?

###### What are other known failure modes?

<!-- For each: Detection, Mitigations, Diagnostics, Testing. Include "this component is down":
fail open or closed, and can it block deploys, drains or scaling? -->

###### What steps should be taken if SLOs are not being met to determine the problem?

## Implementation History

- YYYY-MM-DD: KEP drafted (provisional).

## Drawbacks

## Alternatives

<!-- One subsection per alternative: what it is, why rejected. Include "do nothing" if real. -->

## Infrastructure Needed (Optional)
