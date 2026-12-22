#!/bin/bash
# Vlasnik postaje admin (email je zapisan samo kao otisak jer je spremiste javno).
N=$(docker exec -i supabase-db psql -U supabase_admin -d postgres -v ON_ERROR_STOP=1 -qAt <<'SQL'
begin;
set local session_replication_role = replica;
update public.profiles set role='admin' where id in (select id from auth.users where md5(lower(email))='8c17ec52f56e7ad5c7ac4372cc47b7fd');
commit;
select count(*) from public.profiles where role='admin';
SQL
) || exit 1
[ "$N" -ge 1 ] && echo "ADMIN OK"
