#!/usr/bin/env python3
# Svakih 10 min: ako ceka novi instruktor, posalji mail adminu. Podaci za slanje su samo na serveru.
import subprocess,json,os,smtplib
from email.message import EmailMessage
F='/opt/lekcija/.javljeno'
def q(sql):
    r=subprocess.run(['docker','exec','supabase-db','psql','-U','supabase_admin','-d','postgres','-qAt','-v','ON_ERROR_STOP=1','-c',sql],capture_output=True,text=True,check=True)
    return json.loads(r.stdout.strip() or '[]')
T=q("select coalesce(json_agg(json_build_object('id',id,'ime',display_name,'grad',city,'pred',array_to_string(subjects,', '))),'[]') from public.tutors where not approved")
R=q("select coalesce(json_agg(json_build_object('id','r'||id,'ime','PRIJAVA: '||coalesce(label,what),'grad',reason,'pred',coalesce(note,''))),'[]') from public.reports where not resolved") if q("select to_json(to_regclass('public.reports') is not null)") else []
T+=R
P=q("select coalesce(json_agg(json_build_object('id','d'||p.user_id||'-'||extract(epoch from p.poslano)::bigint,'ime','DOKUMENT: '||t.display_name,'grad',t.city,'pred',coalesce(t.education,''))),'[]') from public.potvrde p join public.tutors t on t.id=p.user_id where p.slika is not null") if q("select to_json(to_regclass('public.potvrde') is not null)") else []
T+=P
done=set(open(F).read().split()) if os.path.exists(F) else set()
new=[t for t in T if str(t['id']) not in done]
# Tko vise ne ceka (odbijen ili odobren) brise se s popisa, pa novo slanje istog profila opet javlja.
if done-{str(t['id']) for t in T}: open(F,'w').write(''.join(str(t['id'])+'\n' for t in T if str(t['id']) in done))
if not new: raise SystemExit
to=q("select coalesce(json_agg(u.email),'[]') from auth.users u join public.profiles p on p.id=u.id where p.role='admin'")
if not to: raise SystemExit('nema admina')
E=dict(l.strip().split('=',1) for l in open('/opt/lekcija/smtp.env') if '=' in l)
m=EmailMessage(); m['Subject']='Lekcija: %s (%d)'%('nova prijava' if any(t['ime'].startswith('PRIJAVA: ') for t in new) else 'dokument čeka provjeru' if all(t['ime'].startswith('DOKUMENT: ') for t in new) else 'novi instruktor čeka odobrenje',len(new))
m['From']='Lekcija <%s>'%E['SMTP_ADMIN_EMAIL']; m['To']=', '.join(to)
m.set_content('\n'.join('- %s, %s: %s'%(t['ime'],t['grad'],t['pred']) for t in new)+'\n\nPregledaj: https://app.lekcija.ba/#/admin\n')
with smtplib.SMTP(E['SMTP_HOST'],int(E['SMTP_PORT']),timeout=30) as s:
    s.starttls(); s.login(E['SMTP_USER'],E['SMTP_PASS']); s.send_message(m)
open(F,'a').write(''.join(str(t['id'])+'\n' for t in new)); print('javljeno',len(new))
