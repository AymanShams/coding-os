# ADR 0003: Campaign Engine Correction Exceptions

- Status: Accepted
- Date: 2026-08-06
- Owner: Coding OS implementation owner
- Approver: Project owner

## Decision

The rollout recorded its sequencing deviations as historical exceptions. The corrections covered the following changes.

1. Restore the exact managed `doc` skill through the verified installer without modifying unrelated skills.
2. Remove remaining repository lifecycle-authority text and validator blind spots in two adopting repositories.
3. Add real mutation testing for critical reducer invariants.
4. Remove retired installed direct command rules while retaining the read-only `case_state.py` tombstone.
5. Restore explicit synchronization for installations that lack the managed policy markers. Preserve managed policy by default on ordinary reinstalls.
6. Validate the campaign-engine replacement and listed corrections across Coding OS and the two adopting repositories. Merge and verify the installed runtime.

This record is historical evidence. It is not lifecycle state, publication authority, or a second engine.

## Historical Exceptions

The following deviations are accepted as historical facts only:

1. The initial repository merges and runtime installation occurred before final acceptance of the actual live heads:
   - In the predecessor repository, PR #41 head `3caf927185cb2aca4ebb76b2593d9812c949df6e` merged as `55014c4205a36f3b284222ece0b8bb6a6f17f31c`, followed by direct-main heads `144bbf6f1ca8cd8f2b8ce87ad4dcb2df90e15199` and `ff8d3e96aabb64705dcb5db52f5b441ced527011`.
   - One adopting repository received another direct change after its merge.
   - In the other repository, the recorded bot review covered an earlier revision than the merged head.
2. The initial acceptance evidence did not include execution by a mutation-testing framework.
3. Direct allow rules for the retired installed `case_state.py` command remained after legacy-engine retirement.
4. Runtime skill reconciliation removed the Coding OS-managed `doc` skill and caused installed runtime bootstrap verification to fail.
5. The immediate exact-file restoration transaction used the installer's prior default policy opt-out behavior. It restored the runtime payload but removed the managed universal policy blocks.
6. Later exact-head inspection exposed two additional repository-text defects: a validator negation false positive in one repository and contradictory merge status in the other. Those defects were corrected before final publication.

These facts do not convert missing evidence into success and do not reactivate any retired command or repository lifecycle gate.

## Alternatives Rejected

- Hide or erase the sequencing deviations.
- Reintroduce the retired engine or retain its direct command permissions as a fallback.
- Remove the managed `doc` skill from the installation.
- Modify unrelated universal skills.
- Make ordinary bundle reinstalls silently remove managed policy.

## Reason

The corrections bring the installed runtime into line with the campaign-engine design, which uses one reducer, one external store and one executable command path.

## Revisit Trigger

A material requirement change requires a new explicit user decision. Historical records in this ADR cannot authorize work.

## Evidence Test

Acceptance required the following checks against the revisions selected for delivery.

- The verified bundle contains the exact managed `doc` skill and preserves every unrelated managed and unmanaged skill.
- An installation without managed policy markers accepts an explicitly authorized policy synchronization.
- A subsequent install with no policy action preserves both managed policy files byte-for-byte and retains their authority record.
- Only exact direct allows targeting the installed retired `case_state.py` path and the exact retired `corepack pnpm run agent:case-state -- --help` alias are removed.
- The pinned fork-based mutation gate kills every behaviorally distinct mutation in the selected critical reducer invariants and reports only exact documented equivalent mutants.
- Validation passes in Coding OS and both adopting repositories.
- The changed files and behavior match the campaign-engine replacement and the corrections listed above.
- The exact merged bundle installs successfully, engine doctor passes, and both repository admission probes pass against that installation.

## Outcome

These corrections stayed within the campaign-engine rollout. The historical exceptions confer no authority on a retired lifecycle mechanism.
