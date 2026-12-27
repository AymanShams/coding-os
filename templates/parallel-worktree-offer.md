# Planning independent software changes

## Manual work

Use the canonical checkout. Sequence changes that touch the same code. Split
independent investigation when helpful. A documentation record grants no
execution authority. Keep status requests read-only.

## Managed work

Put dependent changes in one campaign and attach the combined behavior check
to the last dependent node. For a multi-node merge, name that node as
`publication_authority.integration_node_id` and make it depend on every
earlier node, directly or indirectly. Only that node publishes.
Use a local portfolio only for independent approved
campaigns when the runtime can provide isolation. Portfolio members run in
order. Their separate results do not establish a combined release.

## When the changes must ship together

Identify the owner of integration, the requested combination and the current
target revision. Exercise the shared behavior on the combined candidate.
Use the original approvals and scope. Recheck affected evidence if the
candidate or target moves. Publish only when authorized.
