-- Raspored: termin moze vrijediti svaki tjedan (datum prazan) ili samo za jedan datum. Smije se pokretati vise puta.
alter table public.availability add column if not exists datum date;
do $$ begin
  if not exists (select 1 from pg_constraint where conname = 'availability_datum_dan') then
    alter table public.availability add constraint availability_datum_dan check (datum is null or extract(dow from datum) = weekday);
  end if;
end $$;
-- Isti termin samo jednom: ostaje najstariji zapis.
delete from public.availability a using public.availability b
  where a.id > b.id and a.tutor_id = b.tutor_id and a.weekday = b.weekday
    and a.start_time = b.start_time and a.end_time = b.end_time and a.datum is not distinct from b.datum;
create unique index if not exists availability_jednom
  on public.availability (tutor_id, weekday, start_time, end_time, coalesce(datum, date '1900-01-01'));
notify pgrst, 'reload schema';
