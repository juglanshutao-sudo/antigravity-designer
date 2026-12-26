---
name: antigravity-designer
description: >-
  Standalone zero-API UI/UX design workflow native to Antigravity. Use when
  creating landing pages, redesigning interfaces, breaking AI template cliches,
  drafting standalone HTML/SVG assets, auditing visual/CSS traps, generating
  bespoke focal visuals with `image-generator`, rendering live pages via
  `browser`, or running fresh-context `invoke_subagent` screenshot blind
  critique (9/10+ pass bar).
---

# Antigravity Designer

Elevate UI/UX work out of predictable AI templates using Antigravity's own native tools—no external design APIs, no API keys, and no external coding-agent handoff:

- **`image-generator` subagent** for bespoke focal artwork, transparent overlays, and surface textures when raw CSS boxes feel flat.
- **`browser` subagent** for live rendering, interactive flow checks, and screenshot capture after entrance animations settle.
- **Fresh `invoke_subagent` (`TypeName: "research"`)** reading only screenshot(s) via `read_file` for unbiased `critique` scoring (`>= 9/10` pass bar).
- **Local `scripts/design_kit.py`** for stateless prompt packets, HTML/SVG structural validation, and deterministic CSS/visual QA audits.

## Reference Routing (Read Only What the Task Needs)

- **Aesthetic Checklists & 8 Modes**: Read [references/prompts.md](./references/prompts.md) for the Negative Checklist (AI default traps), Positive Checklist (human designer moves), Neutral technique rules, and `ui` / `ux` synthesis.
- **Double Diamond & Blind Critique Loop**: Read [references/design-methodology.md](./references/design-methodology.md) for the 4-stage flow, `image-generator` / shader craft elevation, `browser` + fresh `invoke_subagent` blind critique (`>= 9/10`), subtraction pass, and human copy handoff.
- **Verified Studio Craft & QA Traps**: Read [references/craft-patterns.md](./references/craft-patterns.md) for 8 visually-verified studio archetypes and 7 real CSS/rendering failure modes (`@layer base` reset collapse, background `<video>` occlusion, contrast, clipping bounds).
- **Gold Spec Skeletons**: Read only the single matching template under [examples/README.md](./examples/README.md) when building in a specific visual archetype.

## Helper Toolkit (`scripts/design_kit.py`)

Run with Python 3.11+ from this skill's `scripts/` directory:

- `python "<skill_dir>/scripts/design_kit.py" prepare <diverge|direction|ui|ux|ui,ux|critique|html|svg> "<goal>" [-f file...] [-i img...] [--seed auto] [--project .] -o <out.md>` — Bundle complete file context, image dimensions, optional hidden inspiration seed, and mode criteria into `.antigravity-designer/`.
- `python "<skill_dir>/scripts/design_kit.py" validate <html|svg> <artifact_path> [--fix-amp]` — Enforce standalone HTML/SVG structural completeness and block `lorem ipsum` / `Logoipsum` / `file://` leaks.
- `python "<skill_dir>/scripts/design_kit.py" audit <file_or_dir>... [--json]` — Scan HTML/CSS/TSX for Tailwind v4 unlayered resets, positioned `<video>`/`<canvas>` missing `z-0`, root-relative `./` path bugs, missing `onError` fallbacks, and advisory AI-cliche smells.

## Antigravity Native Workflow

1. **Diverge (`diverge`)**:
   - For greenfield pages or major redesigns, generate 4 genuinely contrasting visual directions across typography, palette, layout geometry, asymmetric negative space, and metaphor (optionally `--seed auto`). Never rely on vague words like "unique" or "random".
   - Present the options and let the user pick the winning direction before large code edits unless implementation is already explicitly authorized.
2. **Focus & Draft (`direction` -> `html` / `svg`)**:
   - Refine visual intent in 1-2 concrete strokes, then draft standalone `html` or `svg`.
   - Validate standalone drafts with `design_kit.py validate` and preview them live via the `browser` subagent (`Model: "flash"`).
3. **Implement & Elevate Craft (Direct Edit + `image-generator` + `audit`)**:
   - Edit project files directly while reusing existing components, tokens, and patterns; preserve explicit "Do not change" areas.
   - Cover full UX states (`loading`, `error`, `empty`, `success`, `disabled`, `hover`, `focus`, `active`) and natural task models (e.g., inline chip editor instead of split add/delete inputs).
   - Actively break raw "code feel" on one primary focal point using the `image-generator` subagent (bespoke artwork, transparent overlays, or tactile textures) or restrained SVG/CSS shaders (dot grids, ripples, cursor glow), keeping surrounding lists and forms quiet.
   - Run `design_kit.py audit` on modified frontend files and fix all errors before visual critique.
4. **Fresh-Context Blind Critique (`browser` + clean `invoke_subagent`, >= 9/10 Gate)**:
   - Start a local dev/static server if needed, then delegate live rendering, interactive flow testing, and screenshot capture to the `browser` subagent (waiting for entrance stagger/clip animations to settle).
   - Spawn a fresh read-only `invoke_subagent` (`TypeName: "research"`, `Role: "Blind Design Critic"`) passing **ONLY** the screenshot path(s) (read via `read_file`), user goal, and the `critique` packet from `design_kit.py prepare critique ... -i <shot> -o critique.md` — **no source code, CSS justifications, or prior conversation history**.
   - Cross-check findings in the main agent using the 3-step audit rule (`Screenshot -> Spec/Goal -> Source`). Deduct strictly for Negative Checklist defaults and iterate concrete structural/visual fixes (capped at 2-3 refinement passes before asking the user) until the screenshot clears `9/10`.
5. **Final Subtraction & Human Copy Handoff**:
   - Run a subtraction pass to delete explanatory prose blurbs, redundant card containers, gradients, and outer glows; keep labels only where icons are opaque or move hints to hover tooltips.
   - Present final hero headlines, primary CTAs, and empty-state copy cleanly so the user can approve or rewrite them by hand.
