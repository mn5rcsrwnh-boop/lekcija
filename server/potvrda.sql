-- Potvrda obrazovanja: instruktor posalje sliku dokumenta, admin je pregleda, slika se odmah brise. Smije se pokretati vise puta.
begin;
alter table public.tutors add column if not exists provjera text check (provjera in ('diploma','student'));
do $$
begin
  if not exists (select 1 from information_schema.columns where table_schema='public' and table_name='tutor_cards' and column_name='provjera') then
    execute 'create or replace view public.tutor_cards with (security_invoker = true) as select v.*, x.provjera from ('
      || rtrim(pg_get_viewdef('public.tutor_cards'::regclass), '; ' || chr(10)) || ') v join public.tutors x on x.id = v.id';
  end if;
end $$;

-- UNLOGGED: sadrzaj ne ulazi u sigurnosne kopije (backup.sh koristi --no-unlogged-table-data).
create unlogged table if not exists public.potvrde (
  user_id uuid primary key references public.tutors on delete cascade,
  vrsta text not null check (vrsta in ('diploma','student')),
  slika text,
  razlog text,
  poslano timestamptz not null default now()
);
alter table public.potvrde enable row level security;
revoke all on public.potvrde from public, anon, authenticated;

-- Oznaka vrijedi za ime i obrazovanje koje je admin usporedio s dokumentom. Promjena jednog od njih je ponistava.
create or replace function public.potvrda_guard() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() and auth.uid() is not null then
    if tg_op = 'INSERT' or (new.education, new.bio) is distinct from (old.education, old.bio) then
      if char_length(trim(coalesce(new.education, ''))) < 5 then raise exception 'Upiši svoje obrazovanje, npr. student 3. godine matematike.'; end if;
      if char_length(trim(coalesce(new.bio, ''))) < 40 then raise exception 'Opis je prekratak. Napiši barem jednu ili dvije rečenice o sebi.'; end if;
    end if;
    if tg_op = 'INSERT' then new.provjera := null;
    elsif (new.display_name, new.education) is distinct from (old.display_name, old.education) then new.verified := false;
    else new.provjera := old.provjera; end if;
  end if;
  if not new.verified then new.provjera := null; end if;
  return new;
end $$;
drop trigger if exists zz_potvrda_guard on public.tutors;
create trigger zz_potvrda_guard before insert or update on public.tutors for each row execute function public.potvrda_guard();

create or replace function public.potvrda_posalji(p_vrsta text, p_slika text) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not exists (select 1 from tutors where id = auth.uid()) then raise exception 'Prvo spremi instruktorski profil.'; end if;
  if exists (select 1 from bans where user_id = auth.uid()) then raise exception 'Ovaj račun je blokiran. Piši na podrska@lekcija.ba'; end if;
  if p_vrsta is null or p_vrsta not in ('diploma','student') then raise exception 'Odaberi vrstu dokumenta.'; end if;
  if p_slika is null or char_length(p_slika) not between 2000 and 3000000 or p_slika !~ '^/9j/[A-Za-z0-9+/]+=*$' then raise exception 'Slika nije ispravna. Pokušaj s drugom.'; end if;
  insert into potvrde (user_id, vrsta, slika) values (auth.uid(), p_vrsta, p_slika)
    on conflict (user_id) do update set vrsta = excluded.vrsta, slika = excluded.slika, razlog = null, poslano = clock_timestamp();
end $$;

create or replace function public.potvrda_moja() returns json
language sql stable security definer set search_path = public as $$
  select json_build_object('ceka', p.slika is not null, 'razlog', p.razlog) from potvrde p where p.user_id = auth.uid();
$$;
create or replace function public.potvrda_povuci() returns void
language sql security definer set search_path = public as $$ delete from potvrde where user_id = auth.uid(); $$;

create or replace function public.admin_potvrde() returns json
language plpgsql stable security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'Samo za administratora'; end if;
  return (select coalesce(json_agg(json_build_object('id', p.user_id, 'vrsta', p.vrsta, 'poslano', p.poslano, 'ime', t.display_name, 'obrazovanje', t.education) order by p.poslano), '[]')
    from potvrde p join tutors t on t.id = p.user_id where p.slika is not null);
end $$;
create or replace function public.admin_potvrda_slika(p_user uuid) returns json
language plpgsql stable security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'Samo za administratora'; end if;
  return (select json_build_object('slika', p.slika, 'poslano', p.poslano, 'ime', t.display_name, 'obrazovanje', t.education, 'vrsta', p.vrsta)
    from potvrde p join tutors t on t.id = p.user_id where p.user_id = p_user and p.slika is not null);
end $$;
-- p_razlog null = provjereno. Ime, obrazovanje i vrijeme moraju biti isti kao kad je admin gledao sliku.
create or replace function public.admin_potvrda(p_user uuid, p_poslano timestamptz, p_ime text, p_obrazovanje text, p_razlog text default null) returns void
language plpgsql security definer set search_path = public as $$
declare v text;
begin
  if not is_admin() then raise exception 'Samo za administratora'; end if;
  select p.vrsta into v from potvrde p join tutors t on t.id = p.user_id
    where p.user_id = p_user and p.slika is not null and p.poslano = p_poslano and t.display_name = p_ime and t.education is not distinct from p_obrazovanje for update;
  if v is null then raise exception 'Instruktor je u međuvremenu nešto promijenio. Zatvori i otvori ponovno.'; end if;
  if p_razlog is null then
    update tutors set verified = true, provjera = v where id = p_user;
    delete from potvrde where user_id = p_user;
  else
    update potvrde set slika = null, razlog = left(p_razlog, 200) where user_id = p_user;
  end if;
end $$;
revoke all on function public.potvrda_posalji(text,text), public.potvrda_moja(), public.potvrda_povuci(), public.admin_potvrde(), public.admin_potvrda_slika(uuid), public.admin_potvrda(uuid,timestamptz,text,text,text) from public, anon;
grant execute on function public.potvrda_posalji(text,text), public.potvrda_moja(), public.potvrda_povuci(), public.admin_potvrde(), public.admin_potvrda_slika(uuid), public.admin_potvrda(uuid,timestamptz,text,text,text) to authenticated;
-- Mailovi samo onih koji imaju instruktorski profil. Ucenici ovdje ne postoje.
create or replace function public.admin_mailovi() returns json
language plpgsql stable security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'Samo za administratora'; end if;
  return (select coalesce(json_object_agg(t.id, u.email), '{}') from tutors t join auth.users u on u.id = t.id);
end $$;
revoke all on function public.admin_mailovi() from public, anon;
grant execute on function public.admin_mailovi() to authenticated;
notify pgrst, 'reload schema';
commit;
