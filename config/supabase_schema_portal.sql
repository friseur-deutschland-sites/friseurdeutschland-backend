-- FriseurDeutschland Portal Ek Şema
-- Supabase SQL Editor'da çalıştır (supabase_schema.sql'den sonra çalıştır)

-- ── appointments tablosuna puanlama kolonları ─────────────────────────────────
alter table appointments
  add column if not exists review_token text unique default null,
  add column if not exists review_done  boolean default false;

-- ── salon_projects tablosuna konum + logo kolonları ────────────────────────────
alter table salon_projects
  add column if not exists city         text default '',
  add column if not exists latitude     numeric(9,6) default null,
  add column if not exists longitude    numeric(9,6) default null,
  add column if not exists logo_url     text default '',
  add column if not exists cover_photo_url text default '',
  add column if not exists avg_rating   numeric(3,2) default null,
  add column if not exists review_count integer default 0;

-- ── Puanlama tablosu ───────────────────────────────────────────────────────────
create table if not exists reviews (
    id              uuid primary key default gen_random_uuid(),
    project_id      text references salon_projects(project_id),
    appointment_id  uuid references appointments(id),
    review_token    text unique not null,
    rating          smallint not null check (rating between 1 and 5),
    comment         text default '',
    guest_name      text default '',
    created_at      timestamptz default now(),
    verified        boolean default true
);

alter table reviews enable row level security;

drop policy if exists "public_insert_review" on reviews;
create policy "public_insert_review" on reviews
  for insert to anon with check (true);

drop policy if exists "public_read_reviews" on reviews;
create policy "public_read_reviews" on reviews
  for select to anon using (verified = true);

grant insert, select on reviews to anon;
grant all on reviews to service_role;

-- ── Ortalama puanı güncelleyen fonksiyon ──────────────────────────────────────
create or replace function update_salon_rating()
returns trigger language plpgsql security definer as $$
begin
  update salon_projects set
    avg_rating   = (select round(avg(rating)::numeric, 2) from reviews where project_id = NEW.project_id),
    review_count = (select count(*) from reviews where project_id = NEW.project_id)
  where project_id = NEW.project_id;
  return NEW;
end;
$$;

drop trigger if exists trg_update_salon_rating on reviews;
create trigger trg_update_salon_rating
  after insert or update on reviews
  for each row execute function update_salon_rating();

-- ── Konum indeksleri ──────────────────────────────────────────────────────────
create index if not exists idx_salon_projects_city on salon_projects(city);
create index if not exists idx_salon_projects_status on salon_projects(status);

-- ── Portal için Anon görünümü (sadece yayında olan salonlar) ─────────────────
create or replace view public_salons as
  select
    project_id,
    salon_name,
    city,
    latitude,
    longitude,
    logo_url,
    cover_photo_url,
    live_url,
    avg_rating,
    review_count,
    extracted_info->>'address' as address
  from salon_projects
  where status = 'completed' and live_url != '';

grant select on public_salons to anon;
