# EduPredict AI — Light Mode Fix Report

1. **Recharts Light Mode Tooltip (`frontend/src/index.css`):** Added explicit `html:not(.dark) .recharts-default-tooltip` (`#ffffff` bg, `#cbd5e1` border) and `.recharts-tooltip-label` / `.recharts-tooltip-item` (`#0f172a` text) so tooltip titles are crisp dark charcoal on white.
2. **Light Mode Helper Text (`frontend/src/index.css`):** Kept `html:not(.dark) .bg-white .text-slate-400` mapped to `#475569` so muted helper text meets WCAG AA 4.5:1 on white/slate-50 surfaces.
3. **Theme Toggle & Mobile Hamburger Buttons (`PublicLayout.jsx`, `DashboardLayout.jsx`):** Switched button styling from `dark:` class overrides to explicit `theme === 'dark' ? ... : ...` ternary (`border-slate-300 bg-slate-100 text-slate-900 hover:bg-slate-200` in Light Mode) so the Moon and Menu icons render in crisp `#0f172a` on `#f1f5f9`.
4. **Mobile `390x844` Header (`PublicLayout.jsx`, `BrandLogo.jsx`):** Added `whitespace-nowrap`, hid `Research Platform` subtitle below `sm:` (`hidden sm:block`), tightened button padding, and added a responsive mobile navigation drawer (`Home`, `About Project`, `Contact`).
5. **Cutoff Table Density (`CutoffAnalyticsPage.jsx`):** Adjusted cell padding from `p-3.5` to `p-2.5` so provenance badges remain cleanly framed at `1280px` desktop width.
