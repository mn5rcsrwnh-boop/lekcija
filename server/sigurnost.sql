-- Prijave sadrzaja, blokiranje korisnika i filter uvreda (App Store, pravilo 1.2). Smije se pokretati vise puta.
begin;

create table if not exists public.reports (
  id bigserial primary key,
  reporter uuid default auth.uid() references public.profiles on delete set null,
  user_id uuid references public.profiles on delete cascade,
  review_id bigint references public.reviews on delete cascade,
  what text not null default 'profil' check (what in ('profil','recenzija','ucenik')),
  reason text not null check (reason in ('uvreda','lazno','prevara','neprimjereno','drugo')),
  note text check (char_length(note) <= 500),
  label text check (char_length(label) <= 200),
  resolved boolean not null default false,
  created_at timestamptz not null default now()
);
create table if not exists public.blocks (
  blocker uuid not null default auth.uid() references public.profiles on delete cascade,
  blocked uuid not null references public.profiles on delete cascade,
  label text check (char_length(label) <= 200),
  created_at timestamptz not null default now(),
  primary key (blocker, blocked),
  check (blocker <> blocked)
);
create table if not exists public.bans (
  user_id uuid primary key references public.profiles on delete cascade,
  created_at timestamptz not null default now()
);
alter table public.reports enable row level security;
alter table public.blocks enable row level security;
alter table public.bans enable row level security;

drop policy if exists rep_insert on public.reports;
create policy rep_insert on public.reports for insert to authenticated with check (reporter = auth.uid() and not resolved);
drop policy if exists rep_admin_read on public.reports;
create policy rep_admin_read on public.reports for select to authenticated using (public.is_admin());
drop policy if exists rep_admin_upd on public.reports;
create policy rep_admin_upd on public.reports for update to authenticated using (public.is_admin()) with check (public.is_admin());
drop policy if exists bl_own on public.blocks;
create policy bl_own on public.blocks for all to authenticated using (blocker = auth.uid()) with check (blocker = auth.uid());
drop policy if exists ban_read on public.bans;
create policy ban_read on public.bans for select to authenticated using (user_id = auth.uid() or public.is_admin());

revoke all on public.reports, public.blocks, public.bans from anon, authenticated;
grant insert, select on public.reports to authenticated;
grant update (resolved) on public.reports to authenticated;
grant select, insert, delete on public.blocks to authenticated;
grant select on public.bans to authenticated;
grant usage on sequence public.reports_id_seq to authenticated;

-- Najvise 20 prijava dnevno po korisniku.
create or replace function public.reports_guard() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  if (select count(*) from reports where reporter = new.reporter and created_at > now() - interval '1 day') >= 20 then
    raise exception 'Poslano je previše prijava. Pokušaj sutra ili piši na podrska@lekcija.ba';
  end if;
  return new;
end $$;
drop trigger if exists reports_guard on public.reports;
create trigger reports_guard before insert on public.reports for each row execute function public.reports_guard();

-- Rezervacija nije moguca ako je jedna strana blokirala drugu ili je racun zabranjen.
create or replace function public.bookings_block_guard() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  if exists (select 1 from bans where user_id in (new.student_id, new.tutor_id))
     or exists (select 1 from blocks where (blocker = new.student_id and blocked = new.tutor_id)
                                        or (blocker = new.tutor_id and blocked = new.student_id)) then
    raise exception 'Rezervacija kod ovog instruktora nije moguća';
  end if;
  return new;
end $$;
drop trigger if exists zz_block_guard on public.bookings;
create trigger zz_block_guard before insert on public.bookings for each row execute function public.bookings_block_guard();

-- Filter uvreda: javni tekst s psovkama ili uvredama ne moze se objaviti.
create or replace function public.ruzno(t text) returns boolean
language sql immutable set search_path = '' as $$
  select coalesce(translate(lower(t), 'čćšžđ', 'ccszd') ~
    '\m((za|raz|od|s|pod|iz|u)?jeb(e|a|i|o|u|n)|kurv|kurac|kurc|govn|sranj|serem|picka|picku|picke|picko|pizd|drolj|peder|debil|idiot|kreten|retard|nabij[ae]m|fuck|shit|bitch|asshole|cunt|nigg|faggot|whore)', false);
$$;
create or replace function public.tekst_guard() returns trigger
language plpgsql security definer set search_path = public as $$
declare v text; o text;
begin
  if tg_table_name = 'reviews' then
    v := concat_ws(' | ', new.body, new.reply, new.display_name);
    if tg_op = 'UPDATE' then o := concat_ws(' | ', old.body, old.reply, old.display_name); end if;
  else
    v := concat_ws(' | ', new.display_name, new.education, new.bio);
    if tg_op = 'UPDATE' then o := concat_ws(' | ', old.display_name, old.education, old.bio); end if;
  end if;
  if v is distinct from o and ruzno(v) then
    raise exception 'Tekst sadrži uvredljive riječi. Preformuliraj ga pa pokušaj ponovno.';
  end if;
  if exists (select 1 from bans where user_id = auth.uid()) then raise exception 'Ovaj račun je blokiran. Piši na podrska@lekcija.ba'; end if;
  return new;
end $$;
drop trigger if exists zz_tekst_guard on public.reviews;
create trigger zz_tekst_guard before insert or update on public.reviews for each row execute function public.tekst_guard();
drop trigger if exists zz_tekst_guard on public.tutors;
create trigger zz_tekst_guard before insert or update on public.tutors for each row execute function public.tekst_guard();

-- Ime instruktora: treba ime i prezime; poznata povijesna imena, osudjeni ratni zlocinci i likovi iz crtica ne prolaze.
create or replace function public.ime_norm(t text) returns text
language sql immutable set search_path = '' as $$
  select trim(regexp_replace(translate(replace(replace(replace(lower(coalesce(t,'')), 'џ','dz'), 'љ','lj'), 'њ','nj'),
    'čćšžđабвгдђежзијклмнопрстћуфхцчш', 'ccszdabvgddezzijklmnoprstcufhccs'), '[^a-z]+', ' ', 'g'));
$$;
create or replace function public.ime_guard() returns trigger
language plpgsql security definer set search_path = public as $$
declare n text; r text;
begin
  if tg_op = 'UPDATE' and new.display_name is not distinct from old.display_name and not (new.approved and not old.approved) then return new; end if;
  n := ime_norm(new.display_name);
  if new.display_name ~ '[0-9@]' or position(' ' in n) = 0 then
    raise exception 'Upiši svoje pravo ime i prezime.';
  end if;
  for r in select unnest(array['radovan karadzic','ratko mladic','slobodan milosevic','slobodan praljak','ante pavelic','vojislav seselj',
    'zeljko raznatovic','adolf hitler','josif staljin','benito mussolini','josip broz','osama bin laden','miki maus','mickey mouse','donald duck',
    'paja patak','super man','spider man','bat man','john doe']) loop
    if (' '||n||' ') like ('% '||r||' %') or (split_part(n,' ',2)||' '||split_part(n,' ',1)) = r then
      raise exception 'Upiši svoje pravo ime i prezime. Ako se stvarno tako zoveš, piši na podrska@lekcija.ba';
    end if;
  end loop;
  return new;
end $$;
drop trigger if exists zz_ime_guard on public.tutors;
create trigger zz_ime_guard before insert or update on public.tutors for each row execute function public.ime_guard();

-- Admin iskljucuje korisnika: profil nestaje s popisa, buduci sati se otkazuju, nove rezervacije i recenzije nisu moguce.
create or replace function public.admin_ban(p_user uuid, p_on boolean) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'Samo za administratora'; end if;
  if exists (select 1 from profiles where id = p_user and role = 'admin') then raise exception 'Administrator se ne može isključiti'; end if;
  if p_on then
    insert into bans (user_id) values (p_user) on conflict do nothing;
    update tutors set approved = false where id = p_user;
    update bookings set status = 'cancelled' where (tutor_id = p_user or student_id = p_user) and status in ('pending','confirmed') and starts_at > now();
  else
    delete from bans where user_id = p_user;
  end if;
end $$;
revoke all on function public.admin_ban(uuid, boolean) from public, anon;
grant execute on function public.admin_ban(uuid, boolean) to authenticated;

-- Admin odbija profil koji ceka: profil se brise, racun ostaje; po zelji se racun i blokira.
create or replace function public.admin_reject(p_user uuid, p_ban boolean default false) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'Samo za administratora'; end if;
  if exists (select 1 from tutors where id = p_user and approved) then raise exception 'Profil je već odobren. Prvo ga ukloni s popisa.'; end if;
  if exists (select 1 from bookings where tutor_id = p_user) then raise exception 'Instruktor ima satove u povijesti, pa se profil ne briše. Dovoljno je da nije na popisu.'; end if;
  if p_ban then
    if exists (select 1 from profiles where id = p_user and role = 'admin') then raise exception 'Administrator se ne može isključiti'; end if;
    insert into bans (user_id) values (p_user) on conflict do nothing;
  end if;
  delete from tutors where id = p_user;
end $$;
revoke all on function public.admin_reject(uuid, boolean) from public, anon;
grant execute on function public.admin_reject(uuid, boolean) to authenticated;

-- Ucenici: aplikacija nikome, ni administratoru, ne daje popis imena ni mailova. Admin vidi samo zbroj.
drop policy if exists p_self on public.profiles;
create policy p_self on public.profiles for select using (id = auth.uid());
drop policy if exists b_read on public.bookings;
create policy b_read on public.bookings for select using (student_id = auth.uid() or tutor_id = auth.uid());
create or replace function public.admin_stats() returns json
language plpgsql stable security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'Samo za administratora'; end if;
  return json_build_object(
    'students', (select count(*) from profiles where role = 'student'),
    'week', (select count(*) from profiles where role = 'student' and created_at > now() - interval '7 days'),
    'active', (select count(distinct student_id) from bookings),
    'bookings', (select count(*) from bookings));
end $$;
revoke all on function public.admin_stats() from public, anon;
grant execute on function public.admin_stats() to authenticated;

notify pgrst, 'reload schema';
commit;
