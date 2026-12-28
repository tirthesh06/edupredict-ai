# PostgreSQL Production Setup, Migration, Backup & Restore Guide

## 1. Production Database URL
Set `DATABASE_URL` in Render / production `.env`:
```env
DATABASE_URL=postgresql://postgres:<PASSWORD>@<HOST>:5432/edupredict_db?sslmode=require
```
`backend/app/database/config.py` uses `pool_pre_ping=True` for resilient connection pooling and automatically falls back to SQLite (`edupredict.db`) only in local development when `DATABASE_URL` is unset.

## 2. Applying Alembic Migrations
All 20 tables (with primary keys, foreign keys, indexes, and constraints) are managed by Alembic (`backend/alembic/`):
```bash
cd backend
alembic upgrade head
```

## 3. Backup & Restore
**Backup (pg_dump):**
```bash
pg_dump "$DATABASE_URL" -Fc -f edupredict_backup_$(date +%Y%m%d).dump
```
**Restore (pg_restore):**
```bash
pg_restore --clean --if-exists -d "$DATABASE_URL" edupredict_backup_YYYYMMDD.dump
```
