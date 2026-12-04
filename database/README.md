# Supabase Database Setup (Least-Privilege & RLS)

1. Open your Supabase project dashboard -> **SQL Editor**.
2. Paste and execute [`database/supabase_schema.sql`](supabase_schema.sql) to configure:
   - Tables: `public.users`, `public.crop_records`, `public.advisory_records`
   - Least-privilege grants (`REVOKE ALL ... FROM PUBLIC, anon, authenticated` + column-scoped append-only `INSERT` for `anon`, no `UPDATE`/`DELETE`, no unrestricted `SELECT`)
   - Row Level Security policies validating inserts and restricting `SELECT` to `auth.uid()` own rows (`authenticated`) or server-side `service_role`
   - Minimal `public.agrisense_healthcheck()` RPC returning only a boolean
3. Copy `.env.example` to `.env` in the project root:
   - `SUPABASE_URL` + `SUPABASE_KEY` (Publishable key) allows health checks and validated `crop_records` / `advisory_records` writes via `returning="minimal"`, while blocking public `SELECT`/`UPDATE`/`DELETE` and `users` access.
   - To enable server-side `POST /api/users` and `GET /api/records/recent`, also set `SUPABASE_SERVICE_ROLE_KEY` in `.env` (server-side only; never expose in frontend/GitHub).
4. Restart Flask (`python backend/app.py`) and check `GET http://127.0.0.1:5000/api/supabase/status`.
