# Third-party skills and references

The [skill inventory](docs/full-skill-inventory.md) identifies the source, license,
and changes for each bundled skill. The [Mozilla Public License 2.0](LICENSE.md)
applies to Coding OS covered files. Third-party license terms and notices remain
in force for the material they cover.

## Bundled license notices

Keep the license and notice files in each applicable skill directory. The
following upstream notices also accompany the distributed skills.

### PM Skills

The original license applies to material from Paweł Huryn’s PM Skills in
`create-prd`, `customer-journey-map`, `product-strategy`, and `pre-mortem`.
[Original license](https://github.com/phuryn/pm-skills/blob/2b4e4dc1510eb4be06d10bb3196f4705aa30a929/LICENSE)

~~~text
MIT License

Copyright (c) 2026 Pawel Huryn

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
~~~

### Startup Founder Skills

The original license applies to material from Shawn Pang’s Startup Founder Skills
in `process-docs` and `support-docs`.
[Original license](https://github.com/shawnpang/startup-founder-skills/blob/4ad31b43eef3ae3755cc57ec7e435dab4699ab44/LICENSE)

~~~text
MIT License

Copyright (c) 2025 Shawn Pang

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
~~~

### Humanizer

Adapted from Siqi Chen’s Humanizer. The upstream skill credits the contributors to Wikipedia’s Signs of AI writing. The Wikipedia text has its own CC BY-SA 4.0 terms.
[Original MIT license](https://github.com/blader/humanizer/blob/8b3a17889fbf12bedae20974a3c9f9de746ed754/LICENSE) · [Wikipedia contributors and revisions](https://en.wikipedia.org/w/index.php?title=Wikipedia:Signs_of_AI_writing&action=history) · [Wikipedia license](https://creativecommons.org/licenses/by-sa/4.0/)

~~~text
MIT License

Copyright (c) 2025 Siqi Chen

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
~~~

### Vexor

The original license applies to material from ScarletKc’s Vexor skill.
[Original MIT license](https://github.com/scarletkc/vexor/blob/6035d105c6a8e06692d6c09e741a1336c62d54b7/LICENSE)

~~~text
MIT License

Copyright (c) 2025 ScarletKc

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
~~~

### Vercel Agent Skills

The upstream releases used for `composition-patterns`, `react-best-practices`,
`react-native-skills`, and `vercel-optimize` declare MIT in their README.
The three React skill files also carry their upstream author and license metadata.
The pinned releases contain no separate license text.
[React and composition license declaration](https://github.com/vercel-labs/agent-skills/blob/4ec6f84b61cd3c931046c3e6e398f3ae7de372f7/README.md#license) · [Vercel Optimize license declaration](https://github.com/vercel-labs/agent-skills/blob/cb122aa341137e86eb79e568eedd1c07115ba5c3/README.md#license)

## Codex-managed plugins

Install Codex Security, Supabase, and Neon Postgres through Codex. The
[security capability operating model](docs/security-capability-operating-model.md)
lists the plugin skills and explains when to select one.

## Optional install

Forrest Chang’s Karpathy Guidelines skill turns Andrej Karpathy’s observations
into four rules and declares MIT. You can install the upstream skill on its own
or add the optional Coding OS companion alongside it.
[Chang’s upstream skill](https://github.com/multica-ai/andrej-karpathy-skills/blob/2c606141936f1eeef17fa3043a72095b4765b9c2/skills/karpathy-guidelines/SKILL.md) · [Upstream MIT declaration](https://github.com/multica-ai/andrej-karpathy-skills/blob/2c606141936f1eeef17fa3043a72095b4765b9c2/README.md#license)

Mnimiy’s May 9, 2026 extension informed items 5–12 of the optional companion
and earlier Coding OS coding guidance. The companion expresses those ideas as
Codex workflow guidance.
[Mnimiy’s article](https://x.com/Mnilax/status/2053116311132155938)

```powershell
.\scripts\install-external-skills.ps1 -Install forrestchang-andrej-karpathy-skills -ApplyOverlays
```

[Installation guide](docs/external-skills-installation.md) · [External source manifest](external-skills/manifest.json) · [Companion overlay](patches/external-skills/forrestchang-andrej-karpathy-skills/CODING_OS_OVERLAY.md)

## External references

These collections are links for further reading and evaluation. Some contain
components with individual licenses. Check the exact file’s terms before reuse.

| Reference | Use |
|---|---|
| [Anthropic Skills](https://github.com/anthropics/skills) | Skill structure and examples |
| [MiniMax Skills](https://github.com/MiniMax-AI/skills) | Skill packaging examples |
| [GitHub Spec Kit](https://github.com/github/spec-kit) | Spec-driven software development |
| [AGENTS.md](https://github.com/agentsmd/agents.md) | Agent instruction file conventions |
| [ECC](https://github.com/affaan-m/ECC) | Agent harness security and secret handling |
| [Anthropic Cybersecurity Skills](https://github.com/mukul975/Anthropic-Cybersecurity-Skills) | Defensive checklist taxonomy |
| [Addy Osmani Agent Skills](https://github.com/addyosmani/agent-skills) | AI-assisted software delivery practices |
| [Claude Build Workflow](https://github.com/rohunj/claude-build-workflow) | Agent workflow patterns |
| [Claude Code Templates](https://github.com/davila7/claude-code-templates) | Agent and project templates |
| [Supabase Agent Skills](https://github.com/supabase/agent-skills) | Supabase project guidance |
| [OpenAI Agents Python](https://github.com/openai/openai-agents-python) | Agent application architecture |

## Community feedback

The material-decision and fresh-context review practices draw on a public
suggestion by Calm-Dimension3422. It proposed recording decisions, rejected
alternatives, ownership, approval, triggers for revisiting decisions, and
evidence for verification. It also proposed checking the final diff against the
original acceptance criteria for unnecessary changes and hidden dependencies.
[Original comment](https://www.reddit.com/r/codex/comments/1u6pj52/comment/ou0hcvy/)

If you identify a source or attribution that needs correction, open an issue or
pull request with the affected file, the original source, and the applicable
license.
