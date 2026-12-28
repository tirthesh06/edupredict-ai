# Authentication & Security Report

1. **Public Registration Hardened (`POST /api/auth/register`):**
   - Only `student` and `consultant` roles can self-register.
   - Attempting to register as `admin` returns `403 Forbidden`.
   - Frontend `RegisterPage.jsx` validates `confirm_password` and `terms_accepted`.
2. **Admin Provisioning:**
   - Dedicated CLI script `scripts/create_admin.py` and admin-only endpoint `PUT /api/auth/users/{user_id}/role` (`require_roles(["admin"])`) with `AuditLog`.
3. **Authentication & Transport Controls:**
   - Bcrypt password hashing (`backend/app/auth/security.py`).
   - JWT Bearer tokens with expiry (`JWT_ACCESS_TOKEN_EXPIRE_MINUTES`).
   - Rate limiting on `/api/auth/` (`40` req/min/IP) and security headers (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`).
   - Protected routes enforce both frontend `ProtectedRoute` and backend `require_roles(...)`.
