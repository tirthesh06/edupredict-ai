# EduPredict AI — Visual & Responsive QA Report

**Live Target:** `http://localhost:5173`  
**Viewports Tested:** Desktop (`1280x800`) and Mobile (`390x844`)  
**Themes Tested:** Light Mode (`html:not(.dark)`) and Dark Mode (`html.dark`)  

| Route | Portal | Light Mode | Dark Mode | Mobile `390x844` | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `/` | Public | PASS | PASS | PASS | Zero horizontal overflow (`375.2px` inside `390px`); mobile hamburger menu verified |
| `/about` | Public | PASS | PASS | PASS | Cards, headings, and footer subtitle readable |
| `/contact` | Public | PASS | PASS | PASS | Form inputs, labels, and submit CTA high contrast |
| `/login` | Public | PASS | PASS | PASS | Sign In CTA updated to `bg-blue-600`; error banner crisp |
| `/register` | Public | PASS | PASS | PASS | Fixed conflicting `dark:` classes; re-verified both modes |
| `/student/dashboard` | Student | PASS | PASS | N/A | Verified via live registered account (`qa_theme_student_01@example.com`) |
| `/student/prediction` | Student | PASS | PASS | N/A | Form, disclaimer, ML/historical cards legible in both modes |
| `/student/recommendations` | Student | PASS | PASS | N/A | Filters, cards, badges, and Save buttons legible |
| `/student/compare` | Student | PASS | PASS | N/A | Fixed `#0B192C` bar fill -> `#10b981` & tooltip label contrast |
| `/notifications` | Common | PASS | PASS | N/A | Cards, badges, buttons legible |
| `/settings` | Common | PASS | PASS | N/A | Inputs, toggles, buttons legible |
| `/consultant/dashboard` | Consultant | PASS | PASS | N/A | Verified via live registered account (`qa_theme_consultant_01@example.com`) |
| `/consultant/students` | Consultant | PASS | PASS | N/A | Search bar, filters, table readable |
| `/consultant/cutoffs` | Consultant | PASS | PASS | N/A | Fixed `#0B192C` bar fill -> `#3b82f6`, tooltip contrast, and table padding |
| `/consultant/reports` | Consultant | PASS | PASS | N/A | Export cards, PDF/CSV buttons, table readable |
| `/admin/*` | Admin | NOT_BROWSER_TESTED | NOT_BROWSER_TESTED | N/A | Public demo admin login disabled; shares `DashboardLayout` + `index.css` tokens |

*Note on final button polish:* After the second browser pass flagged `dark:` class leakage on the Moon/Menu buttons in Light Mode, `PublicLayout.jsx` and `DashboardLayout.jsx` were updated to deterministic `theme === 'dark'` ternaries and verified via production build (`npm run build`).
