-- Video sobe za online satove (Daily) i mjesecna granica minuta. Smije se pokretati vise puta.
begin;
alter table public.app_settings add column if not exists video_domain text;
alter table public.app_settings add column if not exists video_limit int not null default 9500;
alter table public.app_settings add column if not exists video_poruka text;

-- Bez veze na bookings: potrosnja mora ostati zapisana i kad se racun obrise. Nema imena ni mailova.
create table if not exists public.video_sobe (
  booking_id bigint primary key,
  soba text not null unique,
  starts_at timestamptz not null,
  stanje text not null default 'ceka' check (stanje in ('ceka','otvorena','gotova')),
  minuta int
);
-- Kljuc ovdje stoji najvise minutu, dok ga server ne preuzme u svoju datoteku.
create table if not exists public.tajne (k text primary key, v text not null);
alter table public.video_sobe enable row level security;
alter table public.tajne enable row level security;
revoke all on public.video_sobe, public.tajne from public, anon, authenticated;

-- Za sat koji jos nije zavrsio racuna se najvise moguce: 2 osobe x 70 minuta otvorene sobe.
create or replace function public.video_minuta(t timestamptz) returns int
language sql stable security definer set search_path = public as $$
  select coalesce(sum(coalesce(minuta, 140)), 0)::int from video_sobe
  where date_trunc('month', starts_at at time zone 'utc') = date_trunc('month', t at time zone 'utc');
$$;
revoke all on function public.video_minuta(timestamptz) from public, anon, authenticated;

-- Ide nakon bookings_guard (abecedni red). Link sobe nikad ne upisuje korisnik, samo server.
create or replace function public.video_guard() returns trigger
language plpgsql security definer set search_path = public as $$
declare s app_settings; n text;
begin
  if new.status = 'confirmed' and old.status = 'pending' and new.mode = 'online' then
    select * into s from app_settings limit 1;
    if s.video_domain is null then return new; end if;
    perform pg_advisory_xact_lock(724001);
    if video_minuta(new.starts_at) + 140 > s.video_limit then
      raise exception 'Online satovi su za taj mjesec popunjeni. Javi se na podrska@lekcija.ba pa ćemo otvoriti još mjesta.';
    end if;
    n := 'lekcija-' || new.id || '-' || replace(gen_random_uuid()::text, '-', '');
    insert into video_sobe (booking_id, soba, starts_at) values (new.id, n, new.starts_at)
      on conflict (booking_id) do update set soba = excluded.soba, starts_at = excluded.starts_at, stanje = 'ceka', minuta = null;
    new.room_url := 'https://' || s.video_domain || '.daily.co/' || n;
  elsif auth.uid() is not null then
    new.room_url := old.room_url;
  end if;
  return new;
end $$;
drop trigger if exists zz_video_guard on public.bookings;
create trigger zz_video_guard before update on public.bookings for each row execute function public.video_guard();

create or replace function public.admin_video() returns json
language plpgsql stable security definer set search_path = public as $$
declare s app_settings;
begin
  if not is_admin() then raise exception 'Samo za administratora'; end if;
  select * into s from app_settings limit 1;
  return json_build_object('domena', s.video_domain, 'limit', s.video_limit, 'poruka', s.video_poruka,
    'ceka', exists (select 1 from tajne where k = 'daily'),
    'minuta', video_minuta(now()),
    'satova', (select count(*) from video_sobe where date_trunc('month', starts_at at time zone 'utc') = date_trunc('month', now() at time zone 'utc') and minuta is distinct from 0));
end $$;
create or replace function public.admin_video_key(p text) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'Samo za administratora'; end if;
  if trim(coalesce(p,'')) !~ '^[A-Za-z0-9_-]{20,200}$' then raise exception 'To ne izgleda kao ključ. Kopiraj cijeli API key.'; end if;
  insert into tajne values ('daily', trim(p)) on conflict (k) do update set v = excluded.v;
  update app_settings set video_poruka = null where id;
end $$;
revoke all on function public.admin_video(), public.admin_video_key(text) from public, anon;
grant execute on function public.admin_video(), public.admin_video_key(text) to authenticated;
notify pgrst, 'reload schema';
commit;
