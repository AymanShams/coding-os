# Component Classification

| Class | Components | Authority |
|---|---|---|
| Lifecycle | `campaign_engine/model.py`, `campaign_engine/reducer.py` | Defines immutable state and the only transition relation |
| Durable state | `campaign_engine/store.py` | Owns revisions, epochs, leases, operations, evidence, and outbox state |
| Execution | `campaign_engine/supervisor.py`, `campaign_engine/host.py`, `campaign_engine/evidence.py` | Executes only reducer-authorized work within exact boundaries |
| External effects | `campaign_engine/effects.py` | Executes and reconciles stable publication operations |
| Admission | `campaign_engine/admission.py` | Verifies exact source, worktree, scope, and installed runtime |
| Interface | `campaign_engine/cli.py`, thin hooks and repository adapters | Transports requests and results without adding lifecycle logic |
| Legacy evidence | `campaign_engine/legacy.py`, `case_state.py` retirement stub | Read-only archive access and deterministic command denial |
| Historical routing reference | [v1.5.0 router](https://github.com/AymanShams/coding-os/tree/7b7d8a02b85e0b992741e2adb9e028cea8c5bf19/capability-routing) | Historical source and policy evidence, excluded from current distribution and activation |
| Historical catalogue | [v1.5.0 catalogue](https://github.com/AymanShams/coding-os/tree/7b7d8a02b85e0b992741e2adb9e028cea8c5bf19/capability-index) | Historical schema and sample data, excluded from current distribution and routing authority |
| Knowledge | Skills, templates, and documentation | Guidance only, never lifecycle authority |

Only the reducer decides transitions. Only the SQLite store persists current
lifecycle state. Every other component is a bounded client or effect executor.
The routing reference cannot become live authority through the pack installer.
