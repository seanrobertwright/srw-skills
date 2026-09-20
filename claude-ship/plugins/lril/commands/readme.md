---
name: readme
description: "Generate or refresh a polished repository README by reading the actual codebase and rendering it through othneildrew's Best-README-Template. Use this whenever the user wants to create, write, generate, update, regenerate, refresh, or improve a README — or a \"repo landing page\", \"project front page\", or \"GitHub readme\" — even if they never mention the template by name. Triggers include \"/lril:readme\", \"make a readme\", \"write a readme for this repo\", \"the readme is out of date\", \"give this project a proper readme\". Triggers: /lril:readme, /readme, /lril-readme."
---

# lril:readme — codebase-grounded README generator

Produce a README that a newcomer could actually use, by **deriving its content from the repository
itself** and laying it out in the well-known structure of
[othneildrew/Best-README-Template](https://github.com/othneildrew/Best-README-Template).

The whole value here is **truth-from-the-code**. A README assembled from guesses is worse than none —
it sends people down broken install paths and erodes trust. So the rule of thumb throughout: *every
concrete claim (install command, run command, tech stack, license, requirements) must trace back to
something you actually found in the repo.* Where the template wants something the repo can't supply
(a screenshot, a maintainer's email), leave an obvious placeholder rather than inventing a fact.

## Step 1 — Read the repository before writing a word

Gather the facts the template needs. Look for (adapt to whatever ecosystem this is — Node, Python,
Rust, Go, etc.):

- **Identity & links**: `git remote get-url origin` → parse `github_username` / `repo_name` for badges
  and clone URLs. Project name from the manifest (`package.json` `name`, `pyproject.toml`, `Cargo.toml`,
  `go.mod`) or the repo folder. Any existing top-of-README tagline worth preserving.
- **What it is**: existing `README`, `docs/` (PRD, summary, architecture, context), `package.json`
  `description`, the top-level module/CLI `--help`. This feeds *About The Project*.
- **Built With**: real dependencies and runtime — frameworks/libraries from the manifest + lockfile,
  language version (`.nvmrc`, `engines`, `python_requires`, `rust-toolchain`), notable infra
  (Docker/`docker-compose.yml`, Postgres, etc.). Only list what the project genuinely uses.
- **Getting Started**: prerequisites (runtime + version, Docker, system tools) and the *real* install
  steps — read the actual `scripts` in the manifest, any `Makefile`/`Taskfile`, `.env.example`, and
  setup docs. Prefer copying commands that exist over inventing canonical ones.
- **Usage**: entry points, CLI commands, dev server scripts, example invocations found in code/docs.
- **Roadmap**: real signals only — `docs/`/plans, a TODO/ROADMAP file, open milestones. (In this kind
  of repo, milestone/plan docs under `.agents/` or `docs/` are gold.)
- **Tests / CI**: test command and framework, CI workflow under `.github/workflows`.
- **License**: detect any existing `LICENSE`/`LICENSE.txt` and identify which license it is — but do
  **not** silently assume one. License is a deliberate legal choice, so confirm it with the user in
  Step 2.5 below rather than inferring it from a stray file or defaulting to MIT.
- **Monorepo?**: if there are workspaces/packages, note the layout so *About* and *Usage* reflect it.

Spend your effort here. The quality of the README is capped by how well you understand the repo.

## Step 2 — Protect the existing README

If a `README.md` already exists, **copy it to `README.bak.md` first**, then write the new one to
`README.md`. The old text is precious (it may hold hand-tuned wording); never destroy it without a
recoverable copy. Mention the backup path in your final summary.

## Step 2.5 — Confirm the license (always ask)

A README states the project's license, and that's a legal declaration the maintainer must own — so
**ask the user which license they want** instead of guessing. Present a short menu (use `AskUserQuestion`
so it's a clean pick list). If a `LICENSE` file already exists, detect it and offer the detected license
as the first/recommended option so the README stays consistent with what's there.

Offer these common choices (with a one-line plain-language gloss so a non-lawyer can choose):

- **MIT** — simple and permissive; do anything, just keep the copyright notice. The usual default for OSS.
- **Apache-2.0** — permissive like MIT, plus an explicit patent grant; common for larger/company projects.
- **GPL-3.0** — strong copyleft; derivatives must also be open-sourced under GPL.
- **BSD-3-Clause** — permissive; like MIT with a no-endorsement clause.
- **MPL-2.0** — file-level copyleft; a middle ground between MIT and GPL.
- **The Unlicense** — public domain dedication; no restrictions at all.
- **Proprietary / All rights reserved** — not open source; no license granted.
- (and let them name any other SPDX license via the "Other" option)

After they choose:

- Render the **License** section and the license badge/URL to match the choice (use the correct SPDX
  name and `LICENSE` link).
- If **no `LICENSE` file exists**, offer to create one with the standard text for the chosen license
  (fill in the current year and the maintainer/copyright holder — ask for the name if it isn't
  derivable from git config). Don't fabricate a `LICENSE`; create it only if the user agrees.
- If the existing `LICENSE` **disagrees** with their pick, flag the mismatch and ask which is correct
  before writing — don't quietly contradict the file.

## Step 2.6 — Logo & hero screenshot (ask)

The template opens with a logo and an *About* screenshot. A broken `images/logo.png` link looks worse
than no logo at all, so **don't leave a dangling placeholder — ask the user** what they want:

1. **Detect** existing art first. Look for common candidates (`images/logo.*`, `assets/logo.*`,
   `logo.*`, `.github/logo.*`, `public/logo.*`, `docs/**/logo.*`, and similarly `*screenshot*` /
   `*demo*` images). If found, offer them as the default.
2. **Ask** (an `AskUserQuestion` pick list works well):
   - **Logo**: use the detected file · provide a path or URL · generate/add one later · **none** (omit
     the logo block entirely).
   - **Hero screenshot** (same choices) — only if the user wants the *About The Project* image.
3. **Apply** the answer:
   - Given a **path**, reference it relatively (`<img src="images/logo.png" ...>`); given a **URL**, use
     it directly. Don't copy or move files unless the user asks.
   - If they pick **none**, **delete the whole `<a>…<img>…</a>` logo block** (and the screenshot block)
     rather than leaving a TODO link that renders broken.
   - If they want one **later**, keep the block but as a clearly-marked `<!-- TODO -->` so it's an
     obvious, intentional stub — not a silently broken image.

Keep this lightweight: a project with no art should produce a clean, logo-less README, not a wall of
placeholders.

## Step 3 — Fill the template

Use the section order below (Best-README-Template). Apply these three rules per item:

1. **Derive** anything the code makes knowable — badges' `github_username/repo_name`, clone URL,
   license name, tech stack, scripts.
2. **Placeholder** anything personal/external the repo can't tell you — maintainer email, social
   handles. Use a visible `<!-- TODO: ... -->` so it's obvious, never a fabricated value. (Logo and the
   hero screenshot are handled separately in Step 2.6 — ask, then use or omit; don't leave them as
   broken links.)
3. **Evidence-or-stub** for narrative sections (Roadmap, Contributing, Acknowledgments): populate from
   real signals when they exist; otherwise leave the template's generic stub with a brief
   `<!-- TODO: confirm -->` so nothing reads as an invented fact.

Keep the prose tight and specific to *this* project — strip template boilerplate that doesn't apply
(e.g. drop framework badges the project doesn't use; drop the screenshot block if the user chose
text-only). Better a shorter README that's all true than a long one padded with template filler.

### Template skeleton (reference-style links, like the original)

```markdown
<a id="readme-top"></a>

<!-- Badges: github_username/repo_name derived from `git remote`. Drop any that don't apply. -->
[![Contributors][contributors-shield]][contributors-url]
[![Forks][forks-shield]][forks-url]
[![Stargazers][stars-shield]][stars-url]
[![Issues][issues-shield]][issues-url]
[![License][license-shield]][license-url]
<!-- TODO: add [![LinkedIn][linkedin-shield]][linkedin-url] once you have a profile URL -->

<br />
<div align="center">
  <!-- Logo per Step 2.6: use the user's chosen path/URL below, or DELETE this whole <a>…</a> block if they chose "none". -->
  <a href="https://github.com/github_username/repo_name">
    <img src="images/logo.png" alt="Logo" width="80" height="80">
  </a>

  <h3 align="center">PROJECT_NAME</h3>
  <p align="center">
    ONE_LINE_TAGLINE_DERIVED_FROM_THE_REPO
    <br />
    <a href="DOCS_LINK_OR_REMOVE"><strong>Explore the docs »</strong></a>
    <br /><br />
    <a href="https://github.com/github_username/repo_name/issues">Report Bug</a>
    ·
    <a href="https://github.com/github_username/repo_name/issues">Request Feature</a>
  </p>
</div>

<!-- TABLE OF CONTENTS -->
<details>
  <summary>Table of Contents</summary>
  <ol>
    <li><a href="#about-the-project">About The Project</a>
      <ul><li><a href="#built-with">Built With</a></li></ul>
    </li>
    <li><a href="#getting-started">Getting Started</a>
      <ul>
        <li><a href="#prerequisites">Prerequisites</a></li>
        <li><a href="#installation">Installation</a></li>
      </ul>
    </li>
    <li><a href="#usage">Usage</a></li>
    <li><a href="#roadmap">Roadmap</a></li>
    <li><a href="#contributing">Contributing</a></li>
    <li><a href="#license">License</a></li>
    <li><a href="#contact">Contact</a></li>
    <li><a href="#acknowledgments">Acknowledgments</a></li>
  </ol>
</details>

## About The Project

<!-- Hero screenshot per Step 2.6: use the chosen image, or remove this line if the user chose "none". -->
WHAT_IT_IS_AND_WHY — 2–4 sentences grounded in the repo's docs/description.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

### Built With

REAL_STACK_AS_BADGES_OR_BULLETS  <!-- only what the manifest/lockfile actually shows -->

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## Getting Started

### Prerequisites

REAL_PREREQS  <!-- runtime + version, Docker, system tools actually required -->

### Installation

1. Clone the repo
   ```sh
   git clone https://github.com/github_username/repo_name.git
   ```
2. REAL_INSTALL_STEPS  <!-- copied from the project's actual scripts / setup docs -->

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## Usage

REAL_USAGE — entry points / CLI / dev server, with example commands found in the repo.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## Roadmap

- [ ] EVIDENCE_BASED_ITEMS  <!-- from plans/docs/issues; else a marked stub -->

See the [open issues](https://github.com/github_username/repo_name/issues) for a full list.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## Contributing

Contributions are welcome. Fork → branch → commit → PR. <!-- tailor to any CONTRIBUTING.md found -->

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## License

Distributed under the LICENSE_CHOSEN_IN_STEP_2.5. See `LICENSE` for more information.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## Contact

<!-- TODO: maintainer name / handle / email — fill these in -->
PROJECT_LINK: https://github.com/github_username/repo_name

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## Acknowledgments

- EVIDENCE_BASED_CREDITS  <!-- key deps/tools/inspirations actually used; else trim -->

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- MARKDOWN LINKS & IMAGES (reference-style, like the template) -->
[contributors-shield]: https://img.shields.io/github/contributors/github_username/repo_name.svg?style=for-the-badge
[contributors-url]: https://github.com/github_username/repo_name/graphs/contributors
[forks-shield]: https://img.shields.io/github/forks/github_username/repo_name.svg?style=for-the-badge
[forks-url]: https://github.com/github_username/repo_name/network/members
[stars-shield]: https://img.shields.io/github/stars/github_username/repo_name.svg?style=for-the-badge
[stars-url]: https://github.com/github_username/repo_name/stargazers
[issues-shield]: https://img.shields.io/github/issues/github_username/repo_name.svg?style=for-the-badge
[issues-url]: https://github.com/github_username/repo_name/issues
[license-shield]: https://img.shields.io/github/license/github_username/repo_name.svg?style=for-the-badge
[license-url]: https://github.com/github_username/repo_name/blob/master/LICENSE
```

## Step 4 — Verify before finishing

Re-read the rendered README against the repo and check the things that actually bite users:

- Install/run commands **exist** in the manifest/scripts (no invented `npm run dev` if there's no such
  script).
- `github_username`/`repo_name` resolved from the real remote (no leftover literal placeholders in
  derivable spots).
- License section + badge match the license the user chose in Step 2.5, and the `LICENSE` file is
  consistent with it (kept as-is, or created if they asked).
- Tech stack lists only real dependencies.
- Every remaining placeholder is a visible `<!-- TODO -->`, not a fake value.
- Internal anchor links in the ToC match the section headings.

Then tell the user: the README path written, the backup path (if any), what you **derived** vs. what
you left as **TODO placeholders** for them to fill (logo, screenshot, contact, social), and any section
you trimmed because the repo gave no evidence for it.