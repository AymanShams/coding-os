# Software Review Checklist

## Supervised review

- Requested result and acceptance cases
- Relevant project sources and exclusions
- Base revision and candidate revision
- Staged, unstaged and new files included in the check
- Commands run, inputs, actual results and material gaps
- Findings with evidence, user impact and scope of revalidation
- Verdict for the tested candidate and remaining decisions

Record whether this was an independent review or an implementer self-check.
Use the campaign fields below only for approved managed work.

## Campaign review binding

- Campaign ID:
- Specification digest:
- Repository remote:
- Exact base SHA:
- Exact candidate head SHA:
- Candidate tree:
- Candidate diff digest:
- Reviewer actor ID:
- Reviewer receipt ID:

## Review criteria

Select the criteria that apply to the requested software change.

- Correctness and negative cases
- Reuse and duplication
- Architecture and public interfaces
- Tests and failure recovery
- Performance and resource bounds
- Error handling and observability
- Schemas and migrations
- Role and permission enforcement
- Deployment and installation behavior
- Product-source drift
- Refactoring opportunities inside approved scope

## Findings

| Finding ID | Severity | Blocking | Evidence path | Required repair |
|---|---|---|---|---|
|  |  |  |  |  |

## Validation evidence

| Evidence ID | Command | Candidate head | Exit code | Result |
|---|---|---|---|---|
|  |  |  |  |  |

## Verdict

Record PASS or BLOCK for the frozen candidate. The engine determines repair eligibility.

For a software PASS, identify the scenario, behavior examined and supporting
validation receipt for this version. State any coverage gaps.

Reason:

The reviewer records evidence and findings only. Repository mirrors, comments,
and review prose cannot authorize repair, publication, or another review.
