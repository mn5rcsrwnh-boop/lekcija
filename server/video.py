#!/usr/bin/env python3
# Svake minute: otvori sobe za potvrdjene online satove, zatvori stare, zapisi potrosene minute i javi kad se blizi granica.
# Kljuc za Daily je samo na serveru, u daily.env. Bez njega ova skripta ne radi nista.
import subprocess,json,os,sys,time,fcntl,smtplib,urllib.request,urllib.error,datetime
from email.message import EmailMessage
B=os.environ.get('LK_BASE','/opt/lekcija')+'/'; API=os.environ.get('DAILY_API','https://api.daily.co/v1')
PSQL=os.environ.get('LK_PSQL','docker exec -i supabase-db psql -U supabase_admin -d postgres').split()
L=open(B+'.video-lock','w')
try: fcntl.flock(L,fcntl.LOCK_EX|fcntl.LOCK_NB)
except OSError: sys.exit()
def sql(s): return subprocess.run(PSQL+['-qAt','-v','ON_ERROR_STOP=1'],input=s,capture_output=True,text=True,check=True).stdout.strip()
def q(s): return json.loads(sql("select coalesce(json_agg(x),'[]') from (%s) x"%s))
def lit(s): return "'"+str(s).replace("'","''")+"'"
def api(m,p,key,d=None):
    r=urllib.request.Request(API+p,method=m,data=json.dumps(d).encode() if d is not None else None,headers={'Authorization':'Bearer '+key,'Content-Type':'application/json','User-Agent':'lekcija'})
    try:
        with urllib.request.urlopen(r,timeout=20) as f: return f.status,json.loads(f.read() or b'{}')
    except urllib.error.HTTPError as e:
        try: j=json.loads(e.read())
        except Exception: j={}
        return e.code,j
def opis(c,j): return '%s %s %s'%(c,j.get('error',''),j.get('info',''))
def mail(oznaka,naslov,tekst):
    F=B+'.video-javljeno'; done=open(F).read().split('\n') if os.path.exists(F) else []
    if oznaka in done: return
    to=q("select u.email from auth.users u join public.profiles p on p.id=u.id where p.role='admin'")
    E=dict(l.strip().split('=',1) for l in open(B+'smtp.env') if '=' in l)
    m=EmailMessage(); m['Subject']=naslov; m['From']='Lekcija <%s>'%E['SMTP_ADMIN_EMAIL']; m['To']=', '.join(x['email'] for x in to); m.set_content(tekst)
    with smtplib.SMTP(E['SMTP_HOST'],int(E['SMTP_PORT']),timeout=30) as s: s.starttls(); s.login(E['SMTP_USER'],E['SMTP_PASS']); s.send_message(m)
    open(F,'a').write(oznaka+'\n')
def soba(n,start):
    return {'name':n,'privacy':'public','properties':{'nbf':start-600,'exp':start+3600,'eject_at_room_exp':True,'max_participants':2,'enable_prejoin_ui':True,'enable_chat':True,'enable_screenshare':True,'lang':'user','geo':'eu-central-1'}}

# 1. Novi kljuc iz administracije: provjeri ga probnom sobom, spremi na server i obrisi iz baze.
K=q("select v from public.tajne where k='daily'")
if K:
    k=K[0]['v']; c,j=api('GET','/',k); por=None
    if c==429 or c>=500: sys.exit('daily '+str(c))
    dom=j.get('domain_name') if c==200 else None
    if not dom: por='Ključ nije ispravan ('+opis(c,j).strip()+').'
    else:
        t='lekcija-proba-%d'%time.time(); c,j=api('POST','/rooms',k,soba(t,int(time.time())))
        if c!=200: por='Daily ne dopušta otvaranje sobe: '+opis(c,j).strip()+'. Provjeri je li kartica dodana.'
        else: api('DELETE','/rooms/'+t,k)
    if por is None:
        fd=os.open(B+'daily.env.novo',os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600); os.write(fd,('DAILY_KEY='+k+'\n').encode()); os.close(fd); os.replace(B+'daily.env.novo',B+'daily.env')
        sql("update public.app_settings set video_domain=%s, video_poruka=null"%lit(dom)); print('daily spojen',dom)
    else: sql("update public.app_settings set video_poruka=%s"%lit(por[:300])); print(por)
    sql("delete from public.tajne where k='daily'")
def stanje():
    # Javno, bez kljuca i bez podataka o satovima: sluzi samo za provjeru radi li veza.
    x=q("select video_domain d, video_poruka p, video_limit l, video_minuta(now()) m from public.app_settings")[0]
    t='video %s: %s%s, %s/%s min'%(datetime.datetime.now(datetime.timezone.utc).strftime('%FT%TZ'),'spojeno '+x['d'] if x['d'] else 'nije spojeno',' ('+x['p']+')' if x['p'] else '',x['m'],x['l'])
    if os.path.isdir(B+'app'): open(B+'app/stanje-video.txt','w').write(t+'\n'); os.chmod(B+'app/stanje-video.txt',0o644)
stanje()
if not os.path.exists(B+'daily.env'): sys.exit()
key=open(B+'daily.env').read().strip().split('=',1)[1]; now=time.time()

# 2. Sobe.
R=q("select v.booking_id id,v.soba,v.stanje,extract(epoch from v.starts_at)::bigint t,coalesce(b.status,'nema') status from public.video_sobe v left join public.bookings b on b.id=v.booking_id where v.stanje<>'gotova' order by v.starts_at")
def kraj(r,minuta): sql("update public.video_sobe set stanje='gotova', minuta=%d where booking_id=%d"%(minuta,r['id']))
greske=[]
for r in R:
    ziv=r['status'] in ('confirmed','done'); start=r['t']; prije=now<start-600
    if r['stanje']=='ceka':
        if not ziv or now>start+3600: kraj(r,0); continue
        c,j=api('POST','/rooms',key,soba(r['soba'],start))
        if c==200 or 'already exists' in str(j.get('info','')): sql("update public.video_sobe set stanje='otvorena' where booking_id=%d"%r['id'])
        else: greske.append('sat %d: %s'%(r['id'],opis(c,j)))
    elif not ziv or now>start+5400:
        minuta=0
        if not prije:
            c,j=api('GET','/meetings?limit=100&room='+r['soba'],key)
            if c!=200: greske.append('minute %d: %s'%(r['id'],opis(c,j))); continue
            minuta=sum(-(-int(p.get('duration') or 0)//60) for m in j.get('data',[]) for p in m.get('participants',[]))
        c,j=api('DELETE','/rooms/'+r['soba'],key)
        if c in (200,404): kraj(r,minuta)
        else: greske.append('brisanje %d: %s'%(r['id'],opis(c,j)))
if greske:
    print('\n'.join(greske))
    mail('greska-'+datetime.date.today().isoformat(),'Lekcija: video soba nije otvorena','Nešto ne radi s Daily sobama:\n\n'+'\n'.join(greske)+'\n\nAko piše da nedostaje kartica, dodaj je na dashboard.daily.co.\n')

# 3. Upozorenje prije granice.
for mj in ('now()',"(now()+interval '1 month')"):
    s=q("select video_minuta(%s) m, video_limit l, to_char(%s at time zone 'utc','MM.YYYY') mj from public.app_settings"%(mj,mj))[0]
    for p in (100,80):
        if (s['m']+(140 if p==100 else 0))*100>=s['l']*p:
            mail('%s-%d'%(s['mj'],p),'Lekcija: online satovi, %s'%('granica je dosegnuta' if p==100 else 'blizu besplatne granice'),
              'Mjesec %s: %d od %d minuta (potrošeno i rezervirano).\n\n%s\n\nPregled: https://app.lekcija.ba/#/admin\n'%(s['mj'],s['m'],s['l'],'Novi online satovi za taj mjesec ne mogu se potvrditi. Ako želiš nastaviti uz naplatu, reci Claudeu da podigne granicu.' if p==100 else 'Još ne plaćaš ništa. Kad dođe do granice, novi online satovi se zaustavljaju.')); break
