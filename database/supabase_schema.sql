-- AgriSense AI — Hardened Supabase (PostgreSQL) Schema & Least-Privilege RLS
-- Safe to re-run in Supabase Dashboard -> SQL Editor: uses IF NOT EXISTS and DROP POLICY IF EXISTS.

create extension if not exists pgcrypto;

-- 1. Users table
create table if not exists public.users (
    id uuid primary key default gen_random_uuid(),
    full_name text not null,
    email text unique,
    region text,
    created_at timestamptz not null default now()
);

-- 2. Crop identification records table
create table if not exists public.crop_records (
    id uuid primary key default gen_random_uuid(),
    user_id uuid references public.users(id) on delete set null,
    image_filename text not null,
    image_format text,
    predicted_crop text not null,
    raw_label text,
    confidence numeric(5,2) not null,
    top_predictions jsonb not null default '[]'::jsonb,
    model_architecture text,
    created_at timestamptz not null default now()
);

-- 3. Rule-based advisory records table
create table if not exists public.advisory_records (
    id uuid primary key default gen_random_uuid(),
    user_id uuid references public.users(id) on delete set null,
    crop text not null,
    growth_stage text not null,
    soil_type text not null,
    moisture_condition text not null,
    recommendation_type text not null default 'rule_based',
    applied_rules jsonb not null default '[]'::jsonb,
    created_at timestamptz not null default now()
);

create index if not exists idx_crop_records_created_at
    on public.crop_records (created_at desc);

create index if not exists idx_advisory_records_created_at
    on public.advisory_records (created_at desc);

-- Revoke all broad/default table privileges before granting least privilege
revoke all on table public.users, public.crop_records, public.advisory_records from public, anon, authenticated;
grant usage on schema public to anon, authenticated;

-- Least-privilege table/column grants:
-- * anon (Publishable key): NO SELECT, NO UPDATE, NO DELETE on any table; NO access to public.users;
--   only validated append-only INSERT of non-ownership columns into crop_records & advisory_records.
grant insert (
    image_filename,
    image_format,
    predicted_crop,
    raw_label,
    confidence,
    top_predictions,
    model_architecture
) on table public.crop_records to anon;

grant insert (
    crop,
    growth_stage,
    soil_type,
    moisture_condition,
    recommendation_type,
    applied_rules
) on table public.advisory_records to anon;

-- * authenticated users: read/insert only their own rows (no UPDATE or DELETE)
grant select, insert (id, full_name, email, region)
    on table public.users to authenticated;

grant select, insert (
    user_id,
    image_filename,
    image_format,
    predicted_crop,
    raw_label,
    confidence,
    top_predictions,
    model_architecture
) on table public.crop_records to authenticated;

grant select, insert (
    user_id,
    crop,
    growth_stage,
    soil_type,
    moisture_condition,
    recommendation_type,
    applied_rules
) on table public.advisory_records to authenticated;

-- Enable Row Level Security on all tables
alter table public.users enable row level security;
alter table public.crop_records enable row level security;
alter table public.advisory_records enable row level security;

-- Remove any old permissive policies before creating strict policies
drop policy if exists "Allow select users" on public.users;
drop policy if exists "Allow insert users" on public.users;
drop policy if exists "Users select own profile" on public.users;
drop policy if exists "Users insert own profile" on public.users;

drop policy if exists "Allow select crop_records" on public.crop_records;
drop policy if exists "Allow insert crop_records" on public.crop_records;
drop policy if exists "Crop records select own" on public.crop_records;
drop policy if exists "Crop records insert anon validated" on public.crop_records;
drop policy if exists "Crop records insert authenticated validated" on public.crop_records;

drop policy if exists "Allow select advisory_records" on public.advisory_records;
drop policy if exists "Allow insert advisory_records" on public.advisory_records;
drop policy if exists "Advisory records select own" on public.advisory_records;
drop policy if exists "Advisory records insert anon validated" on public.advisory_records;
drop policy if exists "Advisory records insert authenticated validated" on public.advisory_records;

-- RLS: public.users (authenticated users can read/insert only their own row; zero anon access)
create policy "Users select own profile"
    on public.users
    for select
    to authenticated
    using (auth.uid() = id);

create policy "Users insert own profile"
    on public.users
    for insert
    to authenticated
    with check (
        auth.uid() = id
        and char_length(btrim(full_name)) between 1 and 120
        and (email is null or email ~* '^[^@\s]+@[^@\s]+\.[^@\s]+$')
    );

-- RLS: public.crop_records (authenticated read own rows only; validated insert only)
create policy "Crop records select own"
    on public.crop_records
    for select
    to authenticated
    using (auth.uid() = user_id);

create policy "Crop records insert anon validated"
    on public.crop_records
    for insert
    to anon
    with check (
        user_id is null
        and char_length(btrim(image_filename)) between 1 and 255
        and (image_format is null or upper(image_format) in ('JPEG', 'JPG', 'PNG'))
        and char_length(btrim(predicted_crop)) between 1 and 100
        and confidence >= 0 and confidence <= 100
        and jsonb_typeof(top_predictions) = 'array'
    );

create policy "Crop records insert authenticated validated"
    on public.crop_records
    for insert
    to authenticated
    with check (
        user_id = auth.uid()
        and char_length(btrim(image_filename)) between 1 and 255
        and (image_format is null or upper(image_format) in ('JPEG', 'JPG', 'PNG'))
        and char_length(btrim(predicted_crop)) between 1 and 100
        and confidence >= 0 and confidence <= 100
        and jsonb_typeof(top_predictions) = 'array'
    );

-- RLS: public.advisory_records (authenticated read own rows only; validated rule-based insert only)
create policy "Advisory records select own"
    on public.advisory_records
    for select
    to authenticated
    using (auth.uid() = user_id);

create policy "Advisory records insert anon validated"
    on public.advisory_records
    for insert
    to anon
    with check (
        user_id is null
        and char_length(btrim(crop)) between 1 and 60
        and growth_stage in ('germination', 'vegetative', 'flowering', 'maturity')
        and soil_type in ('loam', 'sandy', 'clay')
        and moisture_condition in ('normal', 'dry_hot', 'humid_rainy')
        and recommendation_type = 'rule_based'
        and jsonb_typeof(applied_rules) = 'array'
    );

create policy "Advisory records insert authenticated validated"
    on public.advisory_records
    for insert
    to authenticated
    with check (
        user_id = auth.uid()
        and char_length(btrim(crop)) between 1 and 60
        and growth_stage in ('germination', 'vegetative', 'flowering', 'maturity')
        and soil_type in ('loam', 'sandy', 'clay')
        and moisture_condition in ('normal', 'dry_hot', 'humid_rainy')
        and recommendation_type = 'rule_based'
        and jsonb_typeof(applied_rules) = 'array'
    );

-- Minimal schema healthcheck RPC (returns only boolean; exposes zero user rows or PII)
create or replace function public.agrisense_healthcheck()
returns boolean
language sql
stable
security definer
set search_path = public, pg_temp
as $$
    select
        to_regclass('public.users') is not null
        and to_regclass('public.crop_records') is not null
        and to_regclass('public.advisory_records') is not null;
$$;

revoke all on function public.agrisense_healthcheck() from public;
grant execute on function public.agrisense_healthcheck() to anon, authenticated;

notify pgrst, 'reload schema';
