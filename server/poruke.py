#!/usr/bin/env python3
# Svake minute: posalji mailove koje je admin napisao u aplikaciji. Podaci za slanje su samo na serveru.
import subprocess,json,os,sys,fcntl,smtplib
from email.message import EmailMessage
from email.utils import formatdate,make_msgid
B=os.environ.get('LK_BASE','/opt/lekcija')+'/'; OD='podrska@lekcija.ba'
PSQL=os.environ.get('LK_PSQL','docker exec -i supabase-db psql -U supabase_admin -d postgres').split()
L=open(B+'.poruke-lock','w')
try: fcntl.flock(L,fcntl.LOCK_EX|fcntl.LOCK_NB)
except OSError: sys.exit()
def sql(s): return subprocess.run(PSQL+['-qAt','-v','ON_ERROR_STOP=1'],input=s,capture_output=True,text=True,check=True).stdout.strip()
def lit(s): return "'"+str(s).replace("'","''")+"'"
# Ako je slanje prekinuto na pola, ne salje se ponovno samo: osoba bi mogla dobiti isti mail dvaput.
sql("update public.poruke set stanje='greska', greska='Slanje je prekinuto. Možda je mail ipak stigao.' where stanje='salje'")
P=[json.loads(x) for x in sql("with s as (update public.poruke set stanje='salje' where stanje='ceka' returning *) select json_build_object('id',s.id,'naslov',s.naslov,'tekst',s.tekst,'za',u.email) from s join auth.users u on u.id=s.user_id").split('\n') if x]
if not P: sys.exit()
E=dict(l.strip().split('=',1) for l in open(B+'smtp.env') if '=' in l)
for p in P:
    try:
        m=EmailMessage(); m['Subject']=p['naslov']; m['From']='Lekcija <%s>'%OD; m['To']=p['za']; m['Date']=formatdate(); m['Message-ID']=make_msgid(domain='lekcija.ba')
        m.set_content(p['tekst'].replace('\r\n','\n')+'\n')
        with smtplib.SMTP(E['SMTP_HOST'],int(E['SMTP_PORT']),timeout=30) as s:
            if not os.environ.get('LK_TEST'): s.starttls(); s.login(E['SMTP_USER'],E['SMTP_PASS'])
            # Kopija ide na podrska@lekcija.ba, da poslano ostane i u sanducicu.
            los=s.send_message(m,to_addrs=[p['za'],OD])
            if p['za'] in los: raise RuntimeError('adresa je odbijena')
        sql("update public.poruke set stanje='poslano', kad=now(), tekst=null where id=%d"%p['id']); print('poslano',p['id'])
    except Exception as e:
        sql("update public.poruke set stanje='greska', greska=%s where id=%d"%(lit(str(e)[:200]),p['id'])); print('greska',p['id'],e)
