# DAARY 2.0 — Design System (Acoustic Studio Console)

## Aesthetic Direction
**Acoustic Studio Console** — inspired by tactile analog recording consoles and warm studio vocal booths rather than generic dark SaaS dashboards. Two surface modes govern the app:
- **Library & Create (`Operate` mode):** calm scannability, crisp 1px structural borders, predictable left-rail desktop navigation, inviting empty state.
- **Karaoke Stage (`Experience` mode):** warm stage vignette and reactive spectrum take over the viewport while transport and mixer controls dock cleanly at the bottom.

## Color Tokens
- `--bg-canvas: #111012` — Deep warm obsidian background
- `--bg-surface: #19181C` — Sidebar rail, panels, mixer console
- `--bg-elevated: #232128` — Interactive inputs, chips, hover surfaces
- `--border-subtle: #2E2B35` — 1px structural elevation borders (never combined with heavy drop shadows)
- `--text-primary: #F4EFEA` — Warm ivory primary text (≥ 14:1 contrast on canvas)
- `--text-secondary: #A39B93` — Warm taupe secondary text (≥ 5.8:1 contrast on surface)
- `--accent-stage: #F0A53B` — Single disciplined stage amber for primary CTAs, active karaoke sweep, and Vocal Guide readout
- `--accent-stage-fg: #14110E` — High-contrast ink on amber primary buttons
- `--state-ready: #4CAF7A` — Offline AI / ready status indicator
- `--state-danger: #E05A47` — Destructive delete actions and error alerts

## Typography
- Primary UI & Stage family: `'Segoe UI Variable', 'Segoe UI', system-ui, -apple-system, sans-serif`
- Fixed desktop `rem` scale (`0.75rem`, `0.8125rem`, `0.875rem`, `1rem`, `1.25rem`, `1.5rem`; Stage lyrics `2.25rem`–`2.65rem`)
- `font-variant-numeric: tabular-nums` on durations, progress percentages, sync offset, and Vocal Guide readout
- Prose line measure kept ≤ 72ch; no all-caps eyebrow labels above headings

## Craft Rules
- Uniform inline SVG icons (`1.75px` stroke, `currentColor`) across all navigation and media controls — zero emoji icons.
- Consistent `10px` radius on panels/controls, `999px` pill radius for genre tags and small chips.
- Custom themed scrollbars, text selection, range slider thumbs, and visible `:focus-visible` amber rings.
- All interactive controls implement default, hover, focus-visible, active, and disabled states.
- Motion stays crisp (`150ms–200ms` ease-out) and purely functional (state change, karaoke sweep, spectrum canvas).
