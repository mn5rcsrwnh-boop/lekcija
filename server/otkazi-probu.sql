-- Jednokratno (26.12.2026.): otkazi probnu rezervaciju 2, u ime ucenika koji ju je napravio. Ponovno pokretanje ne radi nista.
do $$ declare s uuid; begin
  select student_id into s from public.bookings where id = 2 and status = 'confirmed' and starts_at = '2026-12-26 17:00+00';
  if s is null then return; end if;
  perform set_config('request.jwt.claim.sub', s::text, true);
  perform set_config('request.jwt.claims', json_build_object('sub', s, 'role', 'authenticated')::text, true);
  update public.bookings set status = 'cancelled' where id = 2;
end $$;
