# ppt-to-scorm Skill — Design Decisions

Brainstorming session 2026-08-03. Decisions confirmed with Sean; open items at bottom.
Research grounding: `references/scorm-standards.md`, `references/workday-learning.md`, `references/conversion-pipeline.md`.

## Purpose
A Claude Code skill that converts an existing PowerPoint presentation into a SCORM-compliant training package, optimized for upload to **Workday Learning** (CoorsTek's LMS).

## Confirmed decisions

| Area | Decision |
|---|---|
| Users | Sean solo for now; ~3 team members later → skill must be repeatable and self-documenting |
| Source decks | Contain slides + speaker notes, recorded narration, meaningful animations/transitions, and embedded video |
| Rendering | **Smart hybrid**: PNG (2x DPI) + synced narration MP3 for static slides; PowerPoint-rendered MP4 (animations/audio baked in) only for slides with animations or embedded video |
| Conversion engine | **PowerPoint COM automation (win32com)** — PowerPoint is always available on target machines. LibreOffice fallback not needed initially |
| SCORM versions | **Both SCORM 1.2 and SCORM 2004 4th Edition, configurable per course.** Default for Workday: 2004 4th Ed (matches Workday's reported guidelines, 64k suspend_data) |
| SCO structure | Single SCO only (Workday multi-SCO support unverified) |
| Quiz | Optional per course. When wanted: **AI-drafted from slide content**, user reviews/edits before packaging. Default pass score 80% |
| Completion defaults | Quiz present → pass at 80% drives completion. No quiz → **~90% of slides viewed** (Workday quirk: 100% may not register). Overridable per course |
| Navigation | Configurable per course: free vs locked/sequential (enforced in the player, not manifest sequencing) |
| No-narration slides | Skill detects and asks per course: silent / dwell time / (possibly TTS later) |
| Accessibility | Not a priority now; speaker-notes-as-transcript is a cheap future add |
| Branding | CoorsTek-branded player chrome. User points the skill at their own branding resource (logo/colors from existing materials); theme lives in one CSS/theme file |
| Workflow | **Analyze → propose → approve**: skill inspects deck, presents a course plan (per-slide rendering, quiz draft, completion rule, nav mode), user tweaks/approves, then it builds |
| Deliverables | SCORM zip + **local browser preview** (fake-LMS via scorm-again) + **Workday upload guide** (per course) + **test checklist** (SCORM Cloud/sandbox script covering resume, pass, fail-then-retake) + **editable course spec** (course.json saved with source for later rebuilds) |
| Testing path | SCORM Cloud free account (likely same Rustici engine as Workday) → Workday sandbox tenant if available |

## Workday-driven player rules (from research — bake into generated packages)
1. SCORM 2004: report `completion_status=completed` AND `success_status` = `passed` (quiz passed) or `unknown` (no quiz). Never leave `failed` on a completed course unless genuinely failed.
2. Quiz submits **all interactions + score in one burst** at the end (Workday's overnight batch otherwise captures interim running scores).
3. On retake after fail: reset prior result state before re-submitting.
4. Commit at every slide change and quiz submit (corporate proxy timeouts silently kill exit-only commits).
5. No popups / new windows ever (breaks API discovery in Workday).
6. Explicit Exit/Finish affordance on the last slide.
7. `Terminate` wired to `pagehide`/`visibilitychange`, `cmi.exit=suspend` until complete.
8. Keep packages well under Workday's 4 GB cap; warn on large output.
9. Unique interaction IDs per course (reused IDs corrupt Workday reports).

## Proposed skill structure (draft)
```
scorm-skill/
├── SKILL.md                  # skill entry: workflow instructions for Claude
├── DESIGN.md                 # this file
├── references/               # research (SCORM, Workday, pipeline)
├── scripts/
│   ├── analyze_pptx.py       # inventory: slides, notes, narration, <p:timing>, media rels
│   ├── render_slides.py      # win32com: PNG export + per-slide MP4 for animated slides
│   ├── extract_media.py      # narration/audio/video from ppt/media + timings; ffmpeg transcode
│   ├── build_package.py      # manifest gen (1.2/2004), assemble zip, validate
│   └── preview_server.py     # local fake-LMS preview (scorm-again)
├── templates/
│   ├── player/               # index.html, player.js, quiz.js, scorm-wrapper.js, theme.css
│   ├── imsmanifest-12.xml.tmpl
│   └── imsmanifest-2004.xml.tmpl
└── themes/coorstek/          # logo + brand colors (user-provided)
```

## Open items
- [ ] Confirm SCORM 2004 4th Ed recommendation + multi-SCO stance in Workday Community (customer-gated docs)
- [ ] Workday sandbox/TEST tenant — requested 2026-08-03, awaiting answer from admin
- [x] SCORM Cloud free account — created 2026-08-03
- [x] CoorsTek branding — sourced from "Branding Docs" folder (brand.py palette + logo PNGs) into `themes/coorstek/`
- [ ] Decide whether legacy .ppt (not .pptx) decks need support (analyzer currently rejects them with a Save-As message)
- [ ] TTS narration option — deferred; revisit if un-narrated decks become common
- [ ] Whether quiz question bank / randomization is wanted (Workday: avoid shuffle-answers behaviors that broke Captivate courses)
- [ ] First real course: render a narrated/animated deck to exercise the MP4 (CreateVideo) and audio-extraction paths — smoke test used a static deck

## Build log
- 2026-08-03: v1 built and smoke-tested end-to-end (analyze → render via COM → package → preview). Static 9-slide deck converted to a valid SCORM 2004 4th Ed package; manifest/zip validation passing. MP4 and narration paths implemented but not yet exercised by a real deck.
