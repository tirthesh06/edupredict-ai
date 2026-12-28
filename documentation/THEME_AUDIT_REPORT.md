# EduPredict AI — Theme Audit Report

**Audit Date:** 2026-12-28  
**Project:** `d:\EDUPREDICT AI\edupredict-ai`  
**Theme Architecture:** Tailwind CSS `darkMode: 'class'` (`frontend/tailwind.config.js`) + `ThemeContext.jsx` (`edupredict_theme` in `localStorage`) + centralized CSS custom properties and semantic overrides in `frontend/src/index.css` + early hydration script in `frontend/index.html`.

---

## Findings from Code & Live Browser Audit

| Area | Component / File | Issue Identified | Root Cause |
| :--- | :--- | :--- | :--- |
| Public Registration | `frontend/src/pages/public/RegisterPage.jsx` | Light/Dark mode mismatch on outer wrapper, card, and helper text | Redundant `dark:*` classes conflicted with `index.css` `html.dark` semantic overrides |
| Public Login | `frontend/src/pages/public/LoginPage.jsx` | Sign In button (`bg-navy-900`) blended into `#0f172a` card in Dark Mode | Dark navy button background on dark slate card |
| Public Navbar & Mobile (`390x844`) | `frontend/src/layouts/PublicLayout.jsx`, `BrandLogo.jsx` | No mobile nav menu; brand subtitle + buttons overflowed `390px` viewport; footer subtitle `text-slate-400` low contrast on `#0B192C` | Missing mobile menu drawer, unhidden subtitle on `<640px`, muted footer text |
| Theme Toggle & Mobile Hamburger Buttons | `PublicLayout.jsx`, `DashboardLayout.jsx` | Light Mode moon icon & mobile hamburger appeared low contrast | Relied on `dark:` utility classes rather than deterministic `theme === 'dark'` classes |
| Comparison Bar Chart | `frontend/src/pages/shared/CollegeComparisonPage.jsx` | `Avg Package (LPA)` bar (`fill="#0B192C"`) invisible in Dark Mode; bright hover cursor overlay | Hardcoded `#0B192C` fill on `#0f172a` Dark Mode card |
| Cutoff Round Bar Chart & Table | `frontend/src/pages/shared/CutoffAnalyticsPage.jsx` | `Avg Closing Rank` bar (`fill="#0B192C"`) invisible in Dark Mode; provenance badge tight at `1280px` | Hardcoded `#0B192C` fill and `p-3.5` cell padding |
| Recharts Tooltips | `frontend/src/index.css` | Light Mode `.recharts-tooltip-label` appeared faint off-white on white tooltip | Missing explicit `html:not(.dark) .recharts-default-tooltip` & `.recharts-tooltip-label` rules |
