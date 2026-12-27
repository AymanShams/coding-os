# Exact-Head Review Doctrine

This doctrine applies to independent review in an approved software
campaign. In ordinary work, the requested outcome sets the scope. A
request to review a launch proposal may call for a recommendation. A
request to find defects in the implementation calls for evidence of
what breaks and how it affects users.

Review one frozen candidate head and diff against the approved objective,
acceptance criteria, stable product sources, and explicit non-goals.

The review packet binds the campaign, node, specification digest, repository,
base, candidate head, tree, diff digest, allowed paths, validation evidence, and
required reviewer identity.

For each software change, select relevant checks for correctness, reuse,
duplication, architecture, tests, performance, error
handling, public interfaces, schemas, migrations, role and permission
enforcement, deployment behavior, product-source drift, and refactoring inside
the approved scope.

A passing software review names the approved scenario and describes what was
checked on that candidate. Cite the matching passing validation receipt.
A source excerpt alone cannot demonstrate behavior. The existing cohort
shares scenario coverage. Reviewers do not order
repairs or add rounds.

The complete finding set freezes once. One combined repair may address the
frozen blockers. Revalidation runs every relevant command. Closure checks the
original blocker identifiers and records any repair-introduced defects. Any
remaining or new blocking defect fails that exact node. Closure cannot create
another repair or review generation.

A blocker identifies an unmet acceptance expectation, an established invariant
with evidence, or a reproducible regression. Explicit nonblocking observations
remain in the review evidence without authorizing more work. Reviewers check
the actual customer behavior and relevant existing sources. Passing tests,
matching hashes, and a completion label do not substitute for that judgment.

Reviewers are read-only evidence producers. Review prose, comments, labels, and
repository mirrors cannot authorize repair or publication.
