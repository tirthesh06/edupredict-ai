# Website UI & UX Improvement Report

1. **Dark & Light Mode (`ThemeContext.jsx` + `tailwind.config.js` `darkMode: 'class'`):**
   - Added persistent Sun/Moon theme toggle button in both `DashboardLayout.jsx` and `PublicLayout.jsx`.
   - Consistent dark-mode contrast rules in `frontend/src/index.css` across all 36 routes.
2. **Data Provenance & Missing Values:**
   - Official records display `VERIFIED_OFFICIAL` or `OFFICIAL_BUT_PARTIAL` badges.
   - Missing fees and placements display `"Not Published"` / `"Not published in source"` rather than `0`.
3. **Search & Filtering:**
   - `AdminCollegesPage.jsx` supports search, exam, and source (`OFFICIAL` vs `SYNTHETIC_DEMO`) filtering.
   - `CutoffAnalyticsPage.jsx` supports exam, category, academic year, round, JoSAA institute type (`IIT`/`NIT`/`IIIT`/`GFTI`), and data source filtering.
