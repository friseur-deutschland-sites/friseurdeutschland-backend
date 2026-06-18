-- FriseurDeutschland — Supabase Tablo Şeması
-- Supabase Dashboard → SQL Editor → bu dosyayı çalıştır

-- ── Ana Salon Projesi ─────────────────────────────────────────────────────────

create table if not exists salon_projects (
    project_id          text primary key,
    created_at          timestamptz default now(),
    updated_at          timestamptz default now(),
    telegram_user_id    text not null,
    telegram_username   text,
    salon_name          text,
    template_id         text,
    domain_preference   text default 'subdomain' check (domain_preference in ('own_domain', 'subdomain')),
    raw_photo_paths     jsonb default '[]',
    raw_description     text,
    input_language      text default 'de',
    extracted_info      jsonb default '{}',
    transcribed_text    text,
    processed_images    jsonb default '[]',
    image_analysis      jsonb default '{}',
    content             jsonb default '{}',
    build_path          text,
    github_repo_url     text,
    desired_domain      text,
    domain_alternatives jsonb default '[]',
    purchased_domain    text,
    vercel_project_id   text,
    deployment_url      text,
    live_url            text,
    current_step        text default 'waiting_input',
    status              text default 'pending' check (status in ('pending','in_progress','waiting_user','completed','failed')),
    errors              jsonb default '[]',
    retry_count         integer default 0,
    contact_name        text default '',
    contact_phone       text default '',
    contact_email       text default '',
    contact_consent_at  timestamptz,
    partner_telegram_id text default ''
);

-- ── Bot Kullanıcıları ──────────────────────────────────────────────────────────

create table if not exists bot_users (
    username            text primary key,
    password_hash       text not null,
    phone               text default '',
    telegram_user_id    text default '',
    is_active           boolean default true,
    created_at          timestamptz default now()
);

alter table bot_users enable row level security;
grant all privileges on bot_users to service_role;

-- ── Partner Sistemi ────────────────────────────────────────────────────────────

create table if not exists partners (
    telegram_user_id    text primary key,
    name                text not null,
    phone               text,
    email               text,
    commission_rate     numeric(5,2) default 20.00,
    is_active           boolean default true,
    created_at          timestamptz default now()
);

-- ── Salon Ayarları ────────────────────────────────────────────────────────────

create table if not exists salon_settings (
    project_id              text primary key references salon_projects(project_id),
    opening_hours           jsonb default '{}',
    allow_service_selection boolean default true,
    avg_appointment_minutes integer default 60,
    verification_method     text default 'email' check (verification_method in ('email', 'sms')),
    max_advance_days        integer default 30,
    slot_interval_minutes   integer default 15,
    updated_at              timestamptz default now()
);

-- ── Çalışanlar (Mitarbeiter) ──────────────────────────────────────────────────

create table if not exists staff (
    id              uuid primary key default gen_random_uuid(),
    project_id      text references salon_projects(project_id),
    name            text not null,
    gender_type     text not null default 'beide' check (gender_type in ('damen', 'herren', 'beide')),
    working_hours   jsonb default null,
    photo_url       text default '',
    active          boolean default true,
    sort_order      integer default 0,
    created_at      timestamptz default now()
);

-- ── Hizmet Kataloğu ───────────────────────────────────────────────────────────

create table if not exists service_catalog (
    id              uuid primary key default gen_random_uuid(),
    category        text not null check (category in ('damen', 'herren', 'kinder', 'unisex')),
    name_de         text not null,
    default_minutes integer not null default 30,
    sort_order      integer default 0
);

insert into service_catalog (category, name_de, default_minutes, sort_order) values
('damen', 'Haarschnitt (Damen)',             30, 10),
('damen', 'Waschen & Schneiden',             45, 20),
('damen', 'Waschen, Schneiden & Föhnen',     60, 30),
('damen', 'Föhnen',                          20, 40),
('damen', 'Waschen & Föhnen',                30, 50),
('damen', 'Hochsteckfrisur',                 60, 60),
('damen', 'Brautfrisur',                     90, 70),
('damen', 'Farbe (Komplett)',                90, 80),
('damen', 'Farbe (Ansatz)',                  60, 90),
('damen', 'Strähnen / Highlights',          120,100),
('damen', 'Balayage',                        150,110),
('damen', 'Ombre / Sombré',                 120,120),
('damen', 'Glossing / Glanzbehandlung',      45,130),
('damen', 'Keratin-Behandlung',             120,140),
('damen', 'Dauerwelle',                     120,150),
('damen', 'Haarverlängerung (Beratung)',     30,160),
('damen', 'Pflegebehandlung / Kur',          30,170),
('damen', 'Augenbrauen zupfen',              15,180),
('damen', 'Augenbrauen färben',              15,190),
('damen', 'Wimpern färben',                  20,200),
('damen', 'Augenbrauen & Wimpern färben',    25,210),
('herren', 'Herrenhaarschnitt',              20, 10),
('herren', 'Haarschnitt & Waschen',          30, 20),
('herren', 'Haarschnitt & Styling',          30, 30),
('herren', 'Bartschnitt / Bart trimmen',     15, 40),
('herren', 'Bartformen (mit Konturen)',       20, 50),
('herren', 'Nassrasur (klassisch)',           30, 60),
('herren', 'Komplett (Haare + Bart)',         40, 70),
('herren', 'Kontur nachziehen',              10, 80),
('herren', 'Kopfhautmassage',                15, 90),
('herren', 'Haarpflege / Kur',               20,100),
('herren', 'Farbe (Herren)',                 45,110),
('herren', 'Strähnen (Herren)',              60,120),
('kinder', 'Kinderhaarschnitt (bis 12 J.)',  20, 10),
('kinder', 'Kinderhaarschnitt & Waschen',    30, 20),
('unisex', 'Haarberatung',                   30, 10),
('unisex', 'Kopfhautanalyse',                20, 20)
on conflict do nothing;

-- ── Salon Hizmetleri ──────────────────────────────────────────────────────────

create table if not exists salon_services (
    id              uuid primary key default gen_random_uuid(),
    project_id      text references salon_projects(project_id),
    catalog_id      uuid references service_catalog(id),
    custom_minutes  integer default null,
    price_eur       numeric(10,2) default null,
    active          boolean default true,
    sort_order      integer default 0,
    created_at      timestamptz default now(),
    unique(project_id, catalog_id)
);

-- ── Randevu Doğrulama Kodları ─────────────────────────────────────────────────

create table if not exists verification_codes (
    id          uuid primary key default gen_random_uuid(),
    project_id  text not null,
    contact     text not null,
    code        text not null,
    payload     jsonb not null,
    attempts    integer default 0,
    expires_at  timestamptz not null,
    created_at  timestamptz default now()
);

-- ── Randevular ────────────────────────────────────────────────────────────────

create table if not exists appointments (
    id                  uuid primary key default gen_random_uuid(),
    created_at          timestamptz default now(),
    project_id          text references salon_projects(project_id),
    guest_name          text not null,
    guest_email         text,
    guest_phone         text,
    guest_gender        text check (guest_gender in ('damen', 'herren')),
    staff_id            uuid references staff(id),
    selected_services   jsonb default '[]',
    total_minutes       integer not null default 30,
    appointment_date    date not null,
    appointment_time    time not null,
    appointment_end     time not null,
    special_requests    text,
    status              text default 'pending' check (status in ('pending','confirmed','cancelled')),
    verified            boolean default false
);

-- ── RLS & Erişim ─────────────────────────────────────────────────────────────

alter table salon_projects enable row level security;
alter table salon_settings enable row level security;
alter table staff enable row level security;
alter table service_catalog enable row level security;
alter table salon_services enable row level security;
alter table verification_codes enable row level security;
alter table appointments enable row level security;
alter table partners enable row level security;

drop policy if exists "public_insert_appointments" on appointments;
create policy "public_insert_appointments" on appointments
    for insert to anon with check (true);

drop policy if exists "public_read_service_catalog" on service_catalog;
create policy "public_read_service_catalog" on service_catalog
    for select to anon using (true);

drop policy if exists "public_read_salon_services" on salon_services;
create policy "public_read_salon_services" on salon_services
    for select to anon using (true);

drop policy if exists "public_read_staff" on staff;
create policy "public_read_staff" on staff
    for select to anon using (active = true);

drop policy if exists "public_read_salon_settings" on salon_settings;
create policy "public_read_salon_settings" on salon_settings
    for select to anon using (true);

drop policy if exists "public_read_appointments_availability" on appointments;
create policy "public_read_appointments_availability" on appointments
    for select to anon using (status != 'cancelled');

grant usage on schema public to service_role;
grant all privileges on all tables in schema public to service_role;
grant all privileges on all sequences in schema public to service_role;
alter default privileges in schema public grant all on tables to service_role;
alter default privileges in schema public grant all on sequences to service_role;

grant usage on schema public to anon;
grant insert on appointments to anon;
grant select on service_catalog to anon;
grant select on salon_services to anon;
grant select on staff to anon;
grant select on salon_settings to anon;
grant select on appointments to anon;

create index if not exists idx_salon_projects_telegram on salon_projects(telegram_user_id);
create index if not exists idx_appointments_project on appointments(project_id);
create index if not exists idx_appointments_staff on appointments(staff_id);
create index if not exists idx_appointments_date on appointments(appointment_date);
create index if not exists idx_staff_project on staff(project_id);
create index if not exists idx_salon_services_project on salon_services(project_id);
