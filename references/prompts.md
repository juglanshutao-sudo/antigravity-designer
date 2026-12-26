# Design Modes & Aesthetic Checklists

`antigravity-designer` equips Antigravity directly with eight design modes, explicit AI-trap / human-craft checklists, and structured UI/UX synthesis—without external design APIs or cross-agent handoffs.

## 1. Available Modes

| Mode | Stage / Role | Inputs | Output / Format |
| :--- | :--- | :--- | :--- |
| `diverge` | Double Diamond Stage 1 | Product goal + optional brief (`-f`) / `--seed auto` | 4 sharply contrasting visual directions |
| `direction` | Focus & art direction | Product brief / reference page / moodboard | Design imagery Markdown |
| `html` | Standalone HTML concept / candidate sheet | Optional brief, brand tokens, reference mockup | Complete raw HTML (`<!doctype html>...</html>`), checked via `validate html` |
| `svg` | Clean SVG icon, illustration, or handwritten wordmark | Optional brand doc / reference | XML-valid `<svg>...</svg>`, checked via `validate svg` |
| `ui` | Visual & UI critique | Target UI files + screenshots (`-i`) + design tokens (`-f`) | Structured visual fix list + `Do not change` preservation list |
| `ux` | UX & task-flow critique | Component logic, hooks/routes, validation + sequential screenshots | Task-model, control-pattern, and state-feedback fix list |
| `ui,ux` | Parallel independent UI + UX review | Both UI & state/flow files | Two independent reviews, synthesized with UX first |
| `critique` | Fresh-context 10-point blind studio review | Live screenshot(s) + user goal (**no code baggage**) | `X/10` studio score + bold executable fixes (`>= 9/10` pass bar) |

## 2. Aesthetic Checklists

### Negative Checklist (AI Default Traps — Avoid or Penalize Heavily)

Without explicit style direction, models regress toward these predictable defaults:
1. **Blue-purple / violet gradient skins**: classic default AI template skin.
2. **Large rounded-rectangle card stacks**: wrapping every section inside rounded boxes.
3. **Emoji used as icons**: substituting system emojis for deliberate icons or graphic marks.
4. **Cookie-cutter left-text / right-visual hero split**: generic landing-page layout template.
5. **Monochromatic sameness across options**: changing grid arrangement while repeating the exact same palette.
6. **"Prose everywhere"**: adding helper sentences or marketing blurbs beneath every module.
7. **Abstract, hollow, metaphor-heavy copy**: vague AI slogans instead of clear product language.
8. **Safe cartoonish or tacky skeuomorphic panels**: e.g., toy-like rendering for industrial/pro interfaces.
9. **Stacked gradients, outer glows, and nested borders**: gratuitous visual noise.

### Positive Checklist (Human Designer Moves — Pick Selectively)

Draw deliberately on fitting directions during `diverge` / `direction` / `html` / `critique` (never blend all into one screen):
1. **Bold pixel-art direction** with game-like interactive sections and crisp custom graphics.
2. **Isometric 45-degree 3D spatial/city view** where structures represent features and labels follow the scene.
3. **Unconventional / rule-breaking layout**: push elements to viewport edges and break grid symmetry cleanly.
4. **Intentional color + font tension**: unexpected discordant palettes and contrasting typefaces that cohere.
5. **Asymmetric negative space**: off-center, unbalanced breathing room with editorial poise.
6. **Serif + sans-serif pairing**: using typography itself as the primary visual signature.
7. **Image-centered minimalism**: strip gradients, glows, and unnecessary box containers.
8. **Industrial control panel craft**: restrained matte gray base, fine surface grain/ticks, sparse accent color.
9. **Materiality & light craft**: shaders (dot matrices, ripples, light streaks, corona glow), crystal glass, or purposeful 3D elements.
10. **Dynamic storytelling**: one-take flow, frame-scrubbed playback on scroll/pointer, or keyed looping video overlays.

### Neutral Techniques (Judge Strictly by Intent)

- **Dark mode**: the flaw is never dark surfaces themselves—only **dark mode + conventional layout**.
- **Gradients, 3D, and glassmorphism**: intentional focal use raises craft; blanket repetition across cards screams AI cliche.

## 3. Core Review & Synthesis Rules

1. **Keep `ui` / `ux` focused on user-perceptible quality**: Do not drift into CSS lint, code style, or architecture debt during design reviews.
2. **Reuse before invention**: Always look for and reuse existing project components, selectors, tokens, classes, and patterns.
3. **Synthesizing `ui` + `ux`**:
   - Address **UX** structural decisions first (task model, control choice such as inline chip editor vs separate add/delete inputs, loading/error/empty/success/disabled/hover/focus/active states).
   - Apply **UI** visual polish second; when UX and UI conflict, UX structure wins.
4. **Paper-and-ink SVG wordmarks (`svg`)**: Default handwritten wordmarks to hand-shaped paths with pen-pressure/ink tactility and subtle writing animation unless another style was requested; escape bare `&` as `&amp;`.
