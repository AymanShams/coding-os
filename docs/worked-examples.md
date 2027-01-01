# Worked examples

A small CSV exporter provides the same starting point for a supervised bug fix,
a supervised feature that spans two sessions, and an unattended campaign.
Use Core or Full for the first two. Use Full when you explicitly want an
approved campaign to run unattended.

## Fix a defect in an existing repository

Ask Codex to preserve zero quantities in `export_rows(rows, fields)` while
leaving missing quantities blank. Keep the existing comma-separated header and
public function signature. Give it the example input in the check below.

In the canonical checkout, read `src/exporter.py` and its direct tests. A check
such as `row.get(field) or ""` drops a zero value along with `None`. Add a test
through `export_rows` and confirm it first fails on the zero row. Preserve
working changes and correct the value conversion. Include the new test in the
project's normal exporter test group and confirm that the group actually runs
it.

An independent reviewer, when warranted, receives the requirement, staged and
unstaged changes and observed test results. In this example the reviewer finds
that the new test passes when invoked directly but was left outside the
project's normal test collection. Put it in the normal group, run the
relevant suite again, and read the exported bytes. If you have one agent, it
can check collection and output in a separate self-check. Record which kind of
review occurred and which revision and working-tree changes passed.

### Example exporter after the fix

~~~python
import csv
import io


def export_rows(rows, fields):
    output = io.StringIO(newline="")
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(fields)
    for row in rows:
        values = [row.get(field) for field in fields]
        writer.writerow(["" if value is None else value for value in values])
    return output.getvalue()
~~~

### Check the bug fix

~~~python
rows = [{"sku": "A1", "qty": 0}, {"sku": "A2", "qty": None}]
fields = ["sku", "qty"]
assert export_rows(rows, fields) == "sku,qty\nA1,0\nA2,\n"
~~~

## Complete a feature across sessions

Next, ask for a configurable delimiter with "," as the default. When the caller
sets a tab, the output must contain tab separators and preserve the zero and
blank quantities. Reject an empty string and a multi-character delimiter with a
clear error.

In session one, inspect the change and define acceptance. Optionally delegate
the bounded negative-case tests to another worker. Keep edits and decisions
together in the canonical checkout. If validation is unfinished, record the
remaining case and the tested revision or diff in a short handoff.

Suppose someone adjusts `src/exporter.py` between sessions. On return, compare
the handoff with the current branch, HEAD and staged, unstaged and new files.
Confirm the latest user request and rerun tests affected by the intervening
change. In this example the tab export passes, but an empty delimiter silently
uses commas. Preserve the existing work, validate the delimiter before creating
the writer, and rerun both the default and negative cases. Report the accepted
behavior and any remaining delivery decision.

### Example exporter with delimiter support

~~~python
import csv
import io


def export_rows(rows, fields, delimiter=","):
    if not isinstance(delimiter, str) or len(delimiter) != 1:
        raise ValueError("delimiter must be a single character")
    output = io.StringIO(newline="")
    writer = csv.writer(output, delimiter=delimiter, lineterminator="\n")
    writer.writerow(fields)
    for row in rows:
        values = [row.get(field) for field in fields]
        writer.writerow(["" if value is None else value for value in values])
    return output.getvalue()
~~~

### Check the feature and its limits

~~~python
rows = [{"sku": "A1", "qty": 0}, {"sku": "A2", "qty": None}]
fields = ["sku", "qty"]
assert export_rows(rows, fields) == "sku,qty\nA1,0\nA2,\n"
assert export_rows(rows, fields, delimiter="\t") == "sku\tqty\nA1\t0\nA2\t\n"

for invalid in ("", "::"):
    try:
        export_rows(rows, fields, delimiter=invalid)
    except ValueError as error:
        assert "single character" in str(error)
    else:
        raise AssertionError(f"Accepted invalid delimiter {invalid!r}")
~~~

## Run the same feature as an unattended campaign

If the assignment needs to continue unattended, have the user approve the exact
campaign specification on Full. Bind it to the repository revision, delimiter
acceptance checks, allowed paths, attempt budget, review scope and delivery
limits. For local delivery, require an independently reviewed candidate and
proof of the default, custom and invalid delimiter behavior. See the
[campaign guide](campaign-engine.md#local-implementation-campaigns) for the
local-only contract.

- **Interruption.** Use the installed engine command named by the approved
  receipt. Check the surviving work and campaign status before continuing.
  The existing attempt and budget records carry forward across the restart.
- **Retry.** Let the engine decide whether approved correction allowance
  remains for a failed delimiter check. Revalidate within the original scope.
- **Cancellation.** Use the campaign's installed cancellation command when
  asked to stop. A later session preserves that cancelled state.
- **Publication.** Keep this candidate local when the approved contract says
  so. If a separately approved campaign includes publication and its effect is
  uncertain, reconcile the recorded action before issuing any replacement.
