# EduPredict AI — Security Policy & Audit Summary

- **Authentication:** JWT bearer tokens (`HS256`) with expiry (`JWT_ACCESS_TOKEN_EXPIRE_MINUTES`) and `bcrypt` password hashing (`backend/app/auth/security.py`).
- **RBAC:** Server-side `require_roles(...)` guards protect Admin and Consultant endpoints; public registration (`/api/auth/register`) rejects `admin` role requests with HTTP `403`.
- **Rate Limiting & Security Headers:** Auth endpoints rate-limited in `backend/app/main.py`; responses include `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, and `Referrer-Policy: strict-origin-when-cross-origin`.
- **SQL Injection & Error Handling:** All database queries use parameterized SQLAlchemy ORM bindings; unhandled exceptions return generic `500 Internal server error` without stack-trace leaks.
- **Secret Hygiene:** `.env` and `*.db` are excluded via `.gitignore`; production secrets are configured exclusively via Render/Vercel environment variables.
