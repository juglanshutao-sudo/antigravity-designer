# Double Diamond & Fresh-Context Critique Methodology (Antigravity Edition)

This guide translates structured UI/UX design methodology directly into Antigravity's native execution tools: `image-generator`, `browser`, fresh read-only `invoke_subagent`, multimodal `read_file`, and `scripts/design_kit.py`.

## 1. Why Changing the Workflow Matters More Than Switching Models

Language models predict probable next tokens under human-preference alignment, so an unguided "make a unique UI" prompt collapses back toward the predictable mean (blue-purple gradients, rounded cards, left-text/right-image hero splits, emojis, and explanatory prose everywhere).

Breaking out of that predictable zone requires separating **Divergence**, **Focus**, **Polish**, and **Independent Blind Critique** across distinct context windows.

## 2. The Four-Stage Double Diamond Loop

### Stage 1 — Diverge (`diverge`)
Generate **4 genuinely different visual concepts** where **typography, color palette, layout geometry, negative space, and spatial/material metaphor** all differ sharply.

- **Avoid empty adjectives** like `"unique"` or `"random"`.
- **Use concrete levers**:
  - Specific aesthetic directives (pixel/game sections, 45° isometric spatial metaphor, edge-hugging asymmetric layout, tactile industrial console, high-key alabaster HUD).
  - Explicit 4-way non-overlap requirement across fonts, palettes, and layouts.
  - Optional hidden inspiration seed (`design_kit.py prepare diverge "..." --seed auto`)—derive rhythm and contrast from the token without ever rendering the seed string in UI copy.

### Stage 2 — Focus (`direction` -> `html` / target files)
Let the user choose the **1 direction with the strongest tension**.

- Refine intent in 1–2 quick adjustments (e.g., reject cartoonish panels, add subtle matte grain and hairline ticks, constrain accent hue).
- Move straight to `html` concept drafting (validated with `design_kit.py validate` and previewed via the `browser` subagent) or direct implementation once the intent is sharp—do not waste a turn writing a redundant meta-prompt.

### Stage 3 — Polish (UX States + `image-generator` Craft Elevation)
Turn the chosen concept into a resilient product interface:

- **Complete UX & state coverage** (`ux`): ensure natural task models and visible `loading / error / empty / success / disabled / hover / focus / active` states.
- **Elevate "code feel" into "design craft"**: Agents default to raw DOM + CSS boxes unless explicitly directed otherwise. Where it serves focal hierarchy:
  - Invoke Antigravity's built-in **`image-generator` subagent** for bespoke focal artwork, transparent overlays, or tactile surface textures.
  - Add restrained SVG geometry, lightweight shaders (dot matrix, subtle ripples, cursor-tracking ambient glow), or scroll/pointer-scrubbed motion on **one key focal point**, keeping supporting lists and forms quiet.
- **Run `design_kit.py audit`** on modified HTML/CSS/TSX files to catch Tailwind v4 `@layer base` spacing collapses, background `<video>` occlusion (`z-index`), `Logoipsum` / `lorem ipsum` leaks, and broken relative asset paths before visual review.

### Stage 4 — Converge (Fresh-Context Blind Critique + Subtraction + Human Copy)

1. **Empty-Context Blind Critique (`critique`, >= 9/10 Pass Bar)**
   - **Why isolate context**: After coding for several turns, the main Antigravity session carries implementation bias and tends to "polish inside the old box".
   - **How to run natively inside Antigravity**:
     - Start a local dev/static server if needed, then delegate live rendering, interactive flow testing, and screenshot capture to the **`browser` subagent** (`Model: "flash"`), waiting for entrance stagger/clip animations to settle.
     - Verify the `browser` screenshot path against `BROWSER_HOST_FACTS`, and optionally prepare a standalone packet via `design_kit.py prepare critique ... -i <shot> -o critique.md`.
     - Spawn a **fresh read-only `invoke_subagent`** (`TypeName: "research"`, `Role: "Blind Design Critic"`) passing **ONLY** the screenshot path(s) (which it loads via `read_file`), the user goal, and the `critique` criteria — **do NOT pass source code, CSS justifications, or prior turn history**.
     - Cross-check the critic's findings in the main agent using the **3-Step Audit Rule** (`Screenshot -> Goal/Spec -> Source`) so intentional design choices or headless media quirks are not misflagged.
   - **Rubric**: Compare against a top design studio, penalize every Negative Checklist tell, give an honest `X/10` score, and iterate concrete fixes until **`>= 9/10`** (cap automatic passes at 2–3 rounds before checking with the user so you never spin endlessly).

2. **Final Subtraction Pass (Kill "Prose Everywhere")**
   - Delete redundant helper blurbs, marketing filler, unnecessary gradients, outer glows, and nested wrapper cards.
   - Express meaning visually first; keep text labels only for non-obvious icons or move explanations into hover tooltips.
   - Concrete deletion rules (e.g., `"simplify to an image-centered grid; strip gradients, glows, and box wrappers"`) work far better than vague adjectives.

3. **Human Copy Handoff**
   - AI-authored headlines and taglines often sound abstract or metaphor-heavy.
   - Present final user-facing headings, primary CTA labels, and empty-state copy clearly so the user can approve or rewrite them by hand.
