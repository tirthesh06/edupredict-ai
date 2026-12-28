# EduPredict AI — Theme Color Token Reference

Defined in `frontend/src/index.css` (`:root` for Light Mode, `html.dark` for Dark Mode).

| Semantic Token | Light Mode (`:root`) | Dark Mode (`html.dark`) | Usage |
| :--- | :--- | :--- | :--- |
| `--bg-app` | `#f8fafc` | `#020617` | Page / app canvas background |
| `--bg-card` | `#ffffff` | `#0f172a` | Cards, panels, navbar, modals, tooltips |
| `--bg-muted` | `#f1f5f9` | `#1e293b` | Secondary surfaces, table headers, hover rows |
| `--text-primary` | `#0f172a` | `#f8fafc` | Headings, primary copy, table cells |
| `--text-secondary` | `#334155` | `#e2e8f0` | Labels, descriptions, secondary copy |
| `--text-muted` | `#475569` | `#cbd5e1` | Helper text, captions, chart axis labels |
| `--border-subtle` | `#e2e8f0` | `#334155` | Card borders, dividers, input borders (`#475569` in dark inputs) |
| `--input-bg` | `#ffffff` | `#1e293b` | `<input>`, `<select>`, `<textarea>` backgrounds |
| `--link-color` | `#1d4ed8` | `#60a5fa` | Hyperlinks & interactive accents |

## Chart & Status Palette (Theme-Safe)
- **Primary Series / CTA:** `#2563eb` / `#3b82f6` (white text `#ffffff`)
- **Secondary Series:** `#10b981` (Emerald 500 — visible on both `#ffffff` and `#0f172a`)
- **Tooltip Hover Cursor:** `rgba(148, 163, 184, 0.15)`
- **Semantic Badges:** Blue (`#93c5fd` on tinted `#2563eb/20%`), Emerald (`#6ee7b7` on `#10b981/20%`), Amber (`#fcd34d` on `#f59e0b/18%`), Red (`#fca5a5` on `#ef4444/20%`) in Dark Mode; dark high-contrast `-700`/`-800` text on `-50` tints in Light Mode.
