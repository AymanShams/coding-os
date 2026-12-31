# Codex default and managed skills reference

This repo bundles local coding skills directly. Codex default skills and plugin-managed skills remain managed by Codex.

That keeps authentication, connector permissions, MCP configuration, updates, and trust prompts in the system that owns them.

## Included directly

| Category | Location |
|---|---|
| Full local coding skills | `.agents/skills/` |
| Local templates | `templates/` |
| Optional coding guidelines | `docs/coding-guidelines.md` |
| Software technical docs reference | `.agents/skills/artifact-system-designer/references/software-technical-docs-pack.md` |
| Optional command approval rules | `.codex/rules/default.rules` |

## Codex default skills

These are referenced, not copied.

| Skill | Use |
|---|---|
| `skill-installer` | Install skills from repos, folders, or archives |
| `skill-creator` | Create and improve reusable skills |
| `plugin-creator` | Create Codex plugin bundles |
| `openai-docs` | Use official OpenAI and Codex documentation |
| `imagegen` | Generate visual assets when a software project needs them |

## Plugin-managed skills

The full managed skill list is tracked in `codex-capabilities/plugins.manifest.json`.

Consider these plugins when your web project needs the corresponding tools:

1. Build Web Apps
2. GitHub
3. Browser
4. OpenAI Developers
5. Codex Security
6. Superpowers

Install these when the project uses the matching platform or workflow:

1. Vercel
2. Supabase
3. Neon Postgres
4. Chrome
5. Computer Use
6. Cloudflare
7. Build iOS Apps
8. Test Android Apps
9. Documents
10. Document Skills
11. Spreadsheets
12. Presentations
13. Data Analytics
14. Build Web Data Visualization
15. Product Design
16. Understand Anything

## Security capability boundary

Codex Security contributes 13 managed skills covering diff, standard, and deep
scans plus discovery, threat modeling, triage, validation, attack paths, fixes,
hardening, policy definition, vulnerability reports, and approved finding
tracking. This repository records those capabilities but does not copy them.

Supabase and Neon Postgres also remain plugin-managed. Install only the provider
used by the project. Generic PostgreSQL work uses the bundled
`postgres-security-best-practices` skill without assuming a provider connector.

See [Security Capability Operating Model](../docs/security-capability-operating-model.md)
for the exact skill map and fallback rules.

## Why managed capabilities stay managed

Do not copy Codex-managed plugin installation files into this repo.

Plugin-managed skills can change with Codex releases, rely on connector permissions, or call MCP servers and app integrations. Installing them through Codex keeps the capability boundary clear.

The [historical router source](https://github.com/AymanShams/coding-os/tree/7b7d8a02b85e0b992741e2adb9e028cea8c5bf19/capability-routing) is not an installer for these
capabilities. The public installer
does not register it or replace universal routing state.

## Activation steps

1. Follow [Getting Started](../docs/getting-started.md) to install Coding OS.
2. Open Codex Plugins. Install the plugins and connect the services you need
   for your project.
3. Use the [MCP review checklist](../docs/mcp-review-checklist.md) before
   enabling a connected service with sensitive access. Follow the
   [rules guide](../docs/codex-rules.md) if you want command approval rules.
4. Restart Codex and open a new task. For a new project, start with the
   [first project prompt](../templates/first-codex-prompt.md).

## Verification note

Check the [official Codex references](../docs/codex-plugins-mcps-hooks.md#official-codex-references)
for plugin, skill, MCP, and hook behavior in your version.
