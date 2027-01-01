# Pack Design

Reusable guidance belongs with the kind of work it supports. For example,
the coding skill explains how to preserve a patch from source to delivery.
The [philosophy](philosophy.md) explains how to decide when that method
applies. The campaign engine controls only approved automated work.

The release pack contains managed skills, support documentation, the campaign
engine, installer, its explicit campaign hook, schemas, formal model, incident
fixtures, and tests.

`pack.manifest.json` lists required source files and installation ownership.
`install-bundle.manifest.json` records the exact file size and SHA-256 digest of
every installed payload plus one aggregate bundle digest.

The transactional installer verifies one bundle before selecting a profile.
Core projects the manifest's declared support items, install code and skill
payload. It includes all 45 catalogue entries and omits the Full-only client
inside the continuity skill. Full installs the complete bundle, including
campaign runtime and hook. The projected inventory tracks the files actually
owned by the selected installation.

The support and managed skills targets exist for both profiles. The campaign
hook target, registration, database initialization and optional managed policy
apply to Full.

The v1.5.0 source retains [`capability-routing/`](https://github.com/AymanShams/coding-os/tree/7b7d8a02b85e0b992741e2adb9e028cea8c5bf19/capability-routing)
and [`capability-index/`](https://github.com/AymanShams/coding-os/tree/7b7d8a02b85e0b992741e2adb9e028cea8c5bf19/capability-index).
Their deployment examples describe the former system. Use native Codex skill
discovery. The installer rejects both directories in the support payload.

The installed manifest records the selected profile, source commit, bundle
digest, install transaction, target roots and exact promoted-tree digests.
Full retains its existing runtime identity and six-field verification. Core
records a distinct ownership format so older installers can refuse a format
they do not understand.

The external campaign store and read-only legacy archives are durable user
state. They are initialized and verified but are not release payload files and
are not removed by uninstall.
