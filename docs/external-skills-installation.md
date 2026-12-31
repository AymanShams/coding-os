# External skills installation guide

The bundled skills are the primary workflow. External repositories are optional references, and only one upstream skill pack has an install path in this repo.

Do not bulk-install external skill packs into the default Coding OS. Review the source and install only what is needed.

## Codex plugins use a different path

Do not use this external Git installer for Codex Security, Supabase, or Neon
Postgres. Those plugins are installed and updated through Codex, and their
skills remain coupled to Codex-managed MCP or app-connector state.

| Plugin | Treatment |
|---|---|
| Codex Security | Install through Codex. Do not copy its 13 skills into this repository |
| Supabase | Install through Codex for Supabase projects. Keep its provider connector outside repository state |
| Neon Postgres | Install through Codex for Neon projects. Use the bundled provider-neutral PostgreSQL skill for generic database guidance |

`external-skills/manifest.json` tracks reviewed Git sources. It is not a plugin
installer or plugin lockfile. See
[`security-capability-operating-model.md`](security-capability-operating-model.md)
for the plugin and fallback boundaries.

## External sources

| Source | Link | Treatment |
|---|---|---|
| Forrest Chang’s Karpathy Guidelines | https://github.com/multica-ai/andrej-karpathy-skills | Optional pinned skill |
| Anthropic Skills | https://github.com/anthropics/skills | Reference only |
| MiniMax Skills | https://github.com/MiniMax-AI/skills | Reference only |
| GitHub Spec Kit | https://github.com/github/spec-kit | Reference only |
| AGENTS.md | https://github.com/agentsmd/agents.md | Reference only |
| ECC | https://github.com/affaan-m/ECC | Reference only |
| Anthropic Cybersecurity Skills | https://github.com/mukul975/Anthropic-Cybersecurity-Skills | Reference only |
| Addy Osmani Agent Skills | https://github.com/addyosmani/agent-skills | Reference only |
| Claude Build Workflow | https://github.com/rohunj/claude-build-workflow | Reference only |
| Claude Code Templates | https://github.com/davila7/claude-code-templates | Reference only |
| Supabase Agent Skills | https://github.com/supabase/agent-skills | Reference only |
| OpenAI Agents Python | https://github.com/openai/openai-agents-python | Reference only |

## Optional install

Open PowerShell in the Coding OS repository. Use `-List` to check which sources
the installer supports.

```powershell
.\scripts\install-external-skills.ps1 -List
.\scripts\install-external-skills.ps1 -Install forrestchang-andrej-karpathy-skills
```

The installer fetches upstream commits into `.external-sources/`. It stages the
selected skill files directly from the reviewed commit and installs them in
`$HOME/.agents/skills` by default. Reinstalling preserves local changes and
staged edits in an existing upstream checkout. The installer updates the active
skill only after every selected skill has been staged. It moves an existing
target directory to a timestamped backup before putting the new version in place.

The [optional coding guidelines](coding-guidelines.md) include source credits
and show how to apply the ideas in Codex. They remain available independently
of the upstream installation.

## External source review and pinning

Every external source uses the same provenance fields in `external-skills/manifest.json`:

- `license`
- `reviewed_at`
- `pinned_commit`
- `sha256`
- `integrity_control` for installable sources
- `pin_status`

The installer accepts sources marked for optional installation. Use a reviewed
commit to reproduce an installation. For an installable source that has no
pin, `-AllowUnpinned` explicitly selects the current upstream revision.

## Pinning an installable source

1. Review the upstream repository, license, and expected skill path.
2. Choose the exact commit to install.
3. Add that commit to `external-skills/manifest.json` as `pinned_commit`.
4. Add and verify `sha256` when installing from an archive or fixed artifact. For a Git checkout pinned and verified by exact commit, use `not-applicable-git-commit-pin`.
5. Set `pin_status` to `pinned-reviewed`.
6. Set `integrity_control` to `git-commit-pin` for a pinned Git checkout.
7. Run the install command without `-AllowUnpinned`.

## Manual install pattern

Use this only when an external source needs to be installed manually.

```powershell
git clone --no-checkout https://github.com/multica-ai/andrej-karpathy-skills .external-sources\forrestchang-andrej-karpathy-skills
git -C .external-sources\forrestchang-andrej-karpathy-skills fetch --depth 1 origin 2c606141936f1eeef17fa3043a72095b4765b9c2
git -C .external-sources\forrestchang-andrej-karpathy-skills checkout --detach 2c606141936f1eeef17fa3043a72095b4765b9c2
New-Item -ItemType Directory -Force -Path "$HOME\.agents\skills" | Out-Null
Copy-Item .external-sources\forrestchang-andrej-karpathy-skills\skills\karpathy-guidelines "$HOME\.agents\skills\karpathy-guidelines" -Recurse -Force
```

## Migrating from the overlay commands

The former `-ApplyOverlays` switch and `apply-external-skill-overlays.ps1`
command have been retired. Use the install command above without that switch.
The switch reports an error before installation begins. A normal Coding OS upgrade leaves separately installed external companion files
untouched. Reinstalling the upstream skill backs up its previous directory,
including any companion, before replacing the active skill directory.
The former `external-skill-overlay-pack` skill is now `external-skill-management`.

## Review before public release

- Re-check each external link.
- Confirm license compatibility.
- Pin installable external sources before repeatable release instructions are published.
- Do not imply endorsement by the external authors.
- Do not claim Karpathy wording is verbatim.
- Keep this pack's local skill edits separate from upstream source.
