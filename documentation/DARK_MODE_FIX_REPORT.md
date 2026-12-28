# EduPredict AI — Dark Mode Fix Report

1. **Login Primary CTA (`frontend/src/pages/public/LoginPage.jsx`):** Changed Sign In button from `bg-navy-900 hover:bg-navy-800` (which blended into `#0f172a` Dark Mode card) to `bg-blue-600 hover:bg-blue-700 text-white`.
2. **Registration Page (`frontend/src/pages/public/RegisterPage.jsx`):** Removed conflicting `dark:*` utility classes so `index.css` `html.dark` semantic tokens govern card (`#0f172a`), background (`#020617`), inputs (`#1e293b`), and text (`#f8fafc` / `#cbd5e1`) uniformly.
3. **Recharts Dark Mode Bars (`CollegeComparisonPage.jsx`, `CutoffAnalyticsPage.jsx`):** Replaced `#0B192C` bar fills (invisible on `#0f172a` cards) with `#10b981` (Avg Package) and `#3b82f6` (Avg Closing Rank), and set `<Tooltip cursor={{ fill: 'rgba(148, 163, 184, 0.15)' }} />` to eliminate the bright light-gray hover rectangle.
4. **Recharts Dark Mode Tooltips & Axes (`frontend/src/index.css`):** Enforced `#0f172a` tooltip background, `#334155` border, `#f8fafc` label/item text, and `#cbd5e1` axis/legend labels.
5. **Footer Subtitle (`frontend/src/layouts/PublicLayout.jsx`):** Updated footer subtitle from `text-slate-400` to `text-slate-300` on `bg-navy-900`.
