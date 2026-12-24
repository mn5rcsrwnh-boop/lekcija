-- Admin pise mail instruktoru iz aplikacije; poruke.py ga salje s podrska@lekcija.ba. Smije se pokretati vise puta.
begin;
-- UNLOGGED: tekst ne ulazi u sigurnosne kopije, a nakon slanja se brise.
create unlogged table if not exists public.poruke (
  id bigint generated always as identity primary key,
  user_id uuid not null references public.tutors on delete cascade,
  naslov text not null, tekst text,
  kad timestamptz not null default now(),
  stanje text not null default 'ceka' check (stanje in ('ceka','salje','poslano','greska')),
  greska text
);
create index if not exists poruke_user on public.poruke (user_id, id desc);
alter table public.poruke enable row level security;
revoke all on public.poruke from public, anon, authenticated;

create or replace function public.admin_posalji_mail(p_user uuid, p_naslov text, p_tekst text) returns bigint
language plpgsql security definer set search_path = public as $$
declare n text := trim(regexp_replace(coalesce(p_naslov, ''), '[[:cntrl:]]+', ' ', 'g')); t text := trim(coalesce(p_tekst, '')); r bigint;
begin
  if not is_admin() then raise exception 'Samo za administratora'; end if;
  if char_length(n) not between 2 and 150 then raise exception 'Upiši naslov (do 150 znakova).'; end if;
  if char_length(t) not between 10 and 5000 then raise exception 'Poruka mora imati između 10 i 5000 znakova.'; end if;
  perform pg_advisory_xact_lock(hashtext(p_user::text));
  if not exists (select 1 from tutors where id = p_user) then raise exception 'Ovog instruktora više nema.'; end if;
  if exists (select 1 from poruke where user_id = p_user and stanje in ('ceka', 'salje')) then raise exception 'Prethodni mail se još šalje. Pričekaj minutu.'; end if;
  insert into poruke (user_id, naslov, tekst) values (p_user, n, t) returning id into r;
  return r;
end $$;
-- Samo instruktori: adresa i stanje zadnjeg maila.
create or replace function public.admin_poruke() returns json
language plpgsql stable security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'Samo za administratora'; end if;
  return (select coalesce(json_object_agg(t.id, json_build_object('email', u.email, 'kad', p.kad, 'stanje', p.stanje, 'greska', p.greska)), '{}')
    from tutors t join auth.users u on u.id = t.id
    left join lateral (select * from poruke where user_id = t.id order by id desc limit 1) p on true
    where coalesce(u.email, '') <> '');
end $$;
revoke all on function public.admin_posalji_mail(uuid,text,text), public.admin_poruke() from public, anon;
grant execute on function public.admin_posalji_mail(uuid,text,text), public.admin_poruke() to authenticated;
notify pgrst, 'reload schema';
commit;
