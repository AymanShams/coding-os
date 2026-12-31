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

The transactional installer promotes three distinct targets:

- managed skills under the configured skill root
- Coding OS support and executable runtime under the configured Codex home
- the campaign hook under the configured hook root

The v1.5.0 source retains [`capability-routing/`](https://github.com/AymanShams/coding-os/tree/7b7d8a02b85e0b992741e2adb9e028cea8c5bf19/capability-routing)
and [`capability-index/`](https://github.com/AymanShams/coding-os/tree/7b7d8a02b85e0b992741e2adb9e028cea8c5bf19/capability-index).
Their deployment examples describe the former system. Use native Codex skill
discovery. The installer rejects both directories in the support payload.

The installed manifest records source commit, bundle digest, install
transaction, protocol version, schema compatibility, host capability probe
version, payload layout, target roots, and exact promoted-tree digests.

The external campaign store and read-only legacy archives are durable user
state. They are initialized and verified but are not release payload files and
are not removed by uninstall.
